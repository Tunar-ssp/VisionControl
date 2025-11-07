import cv2 as cv
import time
import mediapipe as mp
import math
# from Mousemove import MouseController 
from Modules.FaceMeshModule import FaceMeshDetector


def Calibrate_gaze(N_x, N_y,Place):
    global calibration_data,frames_to_capture
    frames_captured += 1
    if frames_captured <= frames_to_capture:
        calibration_data['N_x'].append(N_x)
        calibration_data['N_y'].append(N_y)
    if frames_captured == frames_to_capture:
        avg_N_x = sum(calibration_data['N_x']) / frames_to_capture
        avg_N_y = sum(calibration_data['N_y']) / frames_to_capture
        calibration_data[Place] = (avg_N_x, avg_N_y)
        calibration_data['N_x'] = []
        calibration_data['N_y'] = []
        print("Calibration complete:", Place)
def start_calibration(N_x, N_y):
    global calibration_data
    places = ['Top-Left', 'Top-Right', 'Bottom-Left', 'Bottom-Right', 'Center']
    calibration_data = {
        'N_x': [],
        'N_y': [],
        'Top-Left': None,
        'Top-Right': None,
        'Bottom-Left': None,
        'Bottom-Right': None,
        'Center': None
    }
    for place in places:
        print(f"Please look at the {place} point and press 'c' to start calibration.")
        while True:
            key = cv.waitKey(1) & 0xFF
            if key == ord('c'):
                Calibrate_gaze(N_x, N_y, place)
                break
    save_calibration_data()


    
def save_calibration_data(filename='calibration_data.txt'):
    global calibration_data
    with open(filename, 'w') as f:
        f.write(str(calibration_data))
    
    


def inner_distance(l, r):
    try:
        L_middle_x, L_middle_y = l[1], l[2]
        R_middle_x, R_middle_y = r[1], r[2]
    except (TypeError, IndexError):
        return None
    origin_x = (L_middle_x + R_middle_x) / 2
    origin_y = (L_middle_y + R_middle_y) / 2
    return origin_x, origin_y
def rotation_angle(l, r):
    try:
        L_middle_x, L_middle_y = l[1], l[2]
        R_middle_x, R_middle_y = r[1], r[2]
    except (TypeError, IndexError):
        return None
    dx = R_middle_x - L_middle_x
    dy = R_middle_y - L_middle_y
    S=math.sqrt(dx*dx + dy*dy)
    angle = cv.fastAtan2(dy, dx)
    return S, angle
def gaze_center(array):
    sum_x=0
    sum_y=0
    for i in array:
        sum_x+=i[1]
        sum_y+=i[2]
    center_x=int(sum_x/len(array))
    center_y=int(sum_y/len(array))
    return center_x, center_y
def gaze_vector(pupil_x,pupil_y,head_angle,head_scale_S,origin_x,origin_y):
    T_x=pupil_x - origin_x
    T_y=pupil_y - origin_y
    R_x=T_x*math.cos(math.radians(-head_angle)) - T_y*math.sin(math.radians(-head_angle))
    R_y=T_x*math.sin(math.radians(-head_angle)) + T_y*math.cos(math.radians(-head_angle))
    N_x=R_x/head_scale_S
    N_y=R_y/head_scale_S
    return N_x, N_y
def avarage_gaze():
    pass    
    
    

# 
# width, height = 1280, 720
width, height = 640, 480
# 


video=cv.VideoCapture(0)
video.set(3,width)
video.set(4,height)

pTime=0
faceMesh=FaceMeshDetector()
# mctrl=MouseController()
lm_left_eye_oval=[33,246,161,160,159,158,157,173,133,155,154,153,145,144,163,72]
lm_left_eye=[471,470,469,472,468]
lm_right_eye_oval=[263,466,388,387,386,385,384,398,362,382,381,380,374,373,390,249]
lm_right_eye=[476,475,474,477,473]

# landmark_eye=sorted(lm_left_eye + lm_right_eye)

calibration_data = {}
frames_to_capture = 30


while True:
    success, frame=video.read()
    _,faces=faceMesh.FaceMeshFind(frame,Draw=False,drawSpec=True)
    if faces:
        try:
            l0=faces[0][468]
            l1=faces[0][471]
            l2=faces[0][470]
            l3=faces[0][469]
            l4=faces[0][472]
            li=faces[0][133]
            r0=faces[0][473]
            r1=faces[0][476]
            r2=faces[0][475]
            r3=faces[0][474]
            r4=faces[0][477]
            ri=faces[0][362]


            origin_x, origin_y=inner_distance(li, ri)
            
            head_scale_S,head_angle=rotation_angle(li, ri)
            
            pupil_x,pupil_y=gaze_center(faces[0][468:478])
            

            N_x,N_y=gaze_vector(pupil_x,pupil_y,head_angle,head_scale_S,origin_x,origin_y)
            print(f'Gaze Vector: X:{N_x} Y:{N_y}')
            start_calibration(N_x, N_y)





            
            # cv.circle(frame,(pupil_x,pupil_y),5,(0,0,255),2)
            # cv.putText(frame,f'Angle:{int(angle)} and Head scale :{S}',(10,70),cv.FONT_HERSHEY_PLAIN,2,(255,0,255),2)
            # cv.circle(frame,(origin_x,origin_y),3,(255,0,0),cv.FILLED)





        except:
            print('no eyes detected')
    
    
    
    for id in lm_left_eye + lm_right_eye:
        try:
            cv.circle(frame,(faces[0][id][1],faces[0][id][2]),3,(0,255,0),cv.FILLED)
        except:
            print('there is no')
    cTime=time.time()
    fps=1/(cTime-pTime)
    pTime=cTime
    cv.putText(frame,f'Fps:{int(fps)}',(10,30),cv.FONT_HERSHEY_PLAIN,2,(255,0,255),2)
    cv.imshow('Video',frame)
    cv.waitKey(10)
