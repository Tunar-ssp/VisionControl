import numpy as np
from screeninfo import get_monitors
import cv2 as cv
import time
import mediapipe as mp
from Mousemove import OptimizedMouseControl as MCtrl
from Modules.HandLandmarks import handDedector
from Modules import HandTrackingModule 
from Modules.AudioControllerMoldule import AudioController


def VolumeControl(lmList,drawBar=True,drawPer=True):
    if len(lmList)>0:

        
        x4,y4=lmList[4][1],lmList[4][2]
        x8,y8=lmList[8][1],lmList[8][2]
        lenline=((x8-x4)**2+(y8-y4)**2)**0.5
        volume=np.interp(lenline,[35,210],[0,150])
        
        # range 35-210
        
        acm.set_volume(volume)
        if drawPer:
            mx,my=(x8+x4)//2,(y8+y4)//2
            cv.circle(frame,(x4,y4),10,(255,0,255),cv.FILLED)
            cv.circle(frame,(x8,y8),10,(255,0,255),cv.FILLED)
            cv.circle(frame,(mx,my),10,(255,0,255),cv.FILLED)
            cv.line(frame,(x4,y4),(x8,y8),(255,0,255),2)
            cv.putText(frame,f'Volume:{int(volume)}%',(mx+30,my),cv.FONT_HERSHEY_PLAIN,2,(255,0,255),3)
            if lenline<35:
                cv.circle(frame,(mx,my),10,(0,0,255),cv.FILLED)
        if drawBar:
            volBar=np.interp(int(acm.get_volume()),[0,150],[300,100])
            cv.rectangle(frame,(10,100),(50,300),(0,255,0),3)
            cv.rectangle(frame,(10,int(volBar)),(50,300),(0,255,0),cv.FILLED)









leftT = 0
rightT = 0
leftHold = False
rightHold = False
Mode_time = 0
Modes=["Volume","Mouse",'A']
modeCount=0
currentMode=None
def Mode(left,frame):
    if left:
        x4, y4 = left[4][1], left[4][2]
        x20, y20 = left[20][1], left[20][2]
        distance = ((x4 - x20) ** 2 + (y4 - y20) ** 2) ** 0.5
        threshold = 40
        current_time = time.time()
        global Mode_time
        if distance < threshold:
            cv.putText(frame, f"Mode switched to: {round(current_time-Mode_time,1)}", ((x20+x4)//2,(y20+y4)//2), cv.FONT_HERSHEY_PLAIN, 2.5, (255, 0, 255), 2)
            
            if current_time - Mode_time > 1.5:
                Mode_time = current_time
                global currentMode
                global modeCount
                modeCount = (modeCount) % (len(Modes))
                currentMode = Modes[modeCount]
                modeCount += 1
                print(f"Switched to mode: {currentMode}")
        else:
            Mode_time = current_time
                
                
    return currentMode


def MouseClick(frame, right,left, drawLine=True):
    global leftT, rightT, leftHold, rightHold
    
    if not left:
        return frame

    x4, y4 = left[4][1], left[4][2]
    x8, y8 = left[8][1], left[8][2]
    x16, y16 = left[16][1], left[16][2]

    leftTime = time.time()
    rightTime = time.time()

    distance_left = ((x4 - x8) ** 2 + (y4 - y8) ** 2) ** 0.5
    distance_right = ((x4 - x16) ** 2 + (y4 - y16) ** 2) ** 0.5
    click_threshold = 50

    # Left finger actions
    if distance_left < click_threshold:

        cv.putText(frame, f"Time:{leftTime - leftT:.2f}", (x8 + 20, y8), cv.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv.putText(frame, "Left Click", (x4 + 20, y4), cv.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        if 3>(leftTime - leftT) > 1.3 and (not leftHold):
            leftHold = True
            mCtrl.left_hold()
            print("Left Hold")
    else:
        if leftHold:
            leftHold = False
            mCtrl.left_release()
            print("Left Release")
        elif 0.5 < (leftTime - leftT) < 1.3:
            mCtrl.left_click()
            print("Left Click")
        leftT = leftTime

    if distance_right < click_threshold:
        cv.putText(frame, f"Time:{rightTime - rightT:.2f}", (x16 + 20, y16), cv.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv.putText(frame, "Right Click", (x4 + 20, y4), cv.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        if (rightTime - rightT) > 1.3 and (not rightHold):
            rightHold = True
            mCtrl.right_hold()
            print("Right Hold")
    else:
        if rightHold:
            rightHold = False
            mCtrl.right_release()
            print("Right Release")
        elif 0.5 < (rightTime - rightT) < 1.3:
            mCtrl.right_click()
            print("Right Click")
        rightT = rightTime

    return frame


    if drawLine:
        cv.line(frame,(x4,y4),(x12,y12),(255,0,0),2)
        cv.line(frame,(x4,y4),(x16,y16),(255,0,0),2)
        cv.circle(frame, (x4, y4), 5, (255, 0, 0), -1)
        cv.circle(frame, (x12, y12), 5, (0, 255, 0), -1)
        cv.circle(frame, (x16, y16), 5, (0, 0, 255), -1)
    return frame

def MouseMove(frame,right,left,drawMouse=True,drawScreen=True):
    global SmoothedMouseX, SmoothedMouseY, alpha
    monitors = get_monitors()
    screen_width = max([m.x + m.width for m in monitors])
    screen_height = max([m.y + m.height for m in monitors])
    if drawScreen:
        for m in monitors:
            x1 = np.interp(m.x, [0, screen_width], [20, frame_width-20])
            y1 = np.interp(m.y, [0, screen_height], [20, frame_height-20])
            x2 = np.interp(m.x + m.width, [0, screen_width], [20, frame_width-20])
            y2 = np.interp(m.y + m.height, [0, screen_height], [20, frame_height-20])
            cv.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0,255,0), 2)
    # Curren Mouse Position
    curentX,curentY = mCtrl.get_current_position()
    # print(f'Current Mouse Position: {curentX}, {curentY}')
    # Move Mouse if right hand detected
    if  right:
        
        px, py=right[8][1],right[8][2]
        px ,py = np.clip(px, 20, frame_width-20) , np.clip(py, 20, frame_height-20)
        # print(f"Finger Position: {px}, {py}")
        MouseX = np.interp(px, [20, frame_width-20], [0, screen_width])
        MouseY = np.interp(py, [20, frame_height-20], [0, screen_height])
        # For smoothing the mouse movement
        SmoothedMouseX = alpha * MouseX + (1 - alpha) * SmoothedMouseX
        SmoothedMouseY = alpha * MouseY + (1 - alpha) * SmoothedMouseY
        
        threshold = 10 
        # Better performance by reducing mini movements
        distance = ((SmoothedMouseX - curentX)**2 + (SmoothedMouseX - curentX)**2)**0.5
        A = time.time()
        if distance > threshold:
            # mCtrl.move_to_position(int(MouseX), int(MouseY))
            mCtrl.move_to_position(int(SmoothedMouseX), int(SmoothedMouseY))


        B = time.time()
        
        
        # print(f'move rate: {1/(B-A):.1f} ops/s')



    if drawMouse:
        mx_mapped = np.interp(curentX, [0, screen_width], [20, frame_width-20])
        my_mapped = np.interp(curentY, [0, screen_height], [20, frame_height-20])
        cv.putText(frame, f"Mouse: {curentX},{curentY}", (int(mx_mapped)+10, int(my_mapped)-10), cv.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,255), 2)
        cv.circle(frame, (int(mx_mapped), int(my_mapped)), 8, (0,0,255), -1)
    
    return frame




_mouse_x, _mouse_y = MCtrl().get_current_position()
MouseX = float(_mouse_x)
MouseY = float(_mouse_y)
alpha = 0.4
SmoothedMouseX = MouseX
SmoothedMouseY = MouseY







handDet = handDedector(detCon=0.5, trackCon=0.5)
mCtrl = MCtrl()
acm = AudioController()
hDet=HandTrackingModule.handDedector(detCon=0.7,trackCon=0.7)

# frame_width = 1280
# frame_height = 720

frame_width = 640
frame_height = 480



video=cv.VideoCapture(0)
video.set(3,frame_width)
video.set(4,frame_height)

ptime = 0
b=0
landmarkList={}




while True:

    # Read Frame
    ret, frame=video.read()
    # Flip Frame because its iversed
    frame=cv.flip(frame,1)
    frame,landmarkList=handDet.findPositions(frame,draw=True)

    if isinstance(landmarkList, dict):
        right = landmarkList.get("Right")
        left = landmarkList.get("Left")
    # if left:MouseClick(frame,right,left)
    # MouseMove(frame,right,left,drawMouse=True,drawScreen=True)
    if left:Mode(left,frame)
    if currentMode=="Mouse":
        MouseMove(frame,right,left,drawMouse=True,drawScreen=True)
        MouseClick(frame,right,left,drawLine=True)
    elif currentMode=="Volume":
        if right:
            VolumeControl(right,drawBar=True,drawPer=True)
        elif left:
            VolumeControl(left,drawBar=True,drawPer=True)
    else:
        pass
    
    
    
    
    
    ctime=time.time()
    fps=1/(ctime-ptime)
    ptime=ctime

    
    
    cv.putText(frame, f'FPS: {int(fps)}', (10,30), cv.FONT_HERSHEY_SIMPLEX, 1, (255,0,0), 2)

    cv.imshow("Monitors + Mouse+ Video", frame)


    cv.waitKey(1)




