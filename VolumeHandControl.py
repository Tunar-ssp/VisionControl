import cv2 as cv 
import mediapipe as mp
import time
import numpy as np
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
        
        
        

        

        



acm = AudioController()




# 
wCam,hCam=640,480
# 

hDet=HandTrackingModule.handDedector(detCon=0.7,trackCon=0.7)




video = cv.VideoCapture(0)
video.set(3,wCam)
video.set(4,hCam)

pTime=0
maxlenline=0

while True:
    success , frame = video.read()
    frame=cv.flip(frame,1)
    
    hDet.findHands(frame)
    lmLists=hDet.findPositions(frame)
    right=lmLists.get("Right")
    left=lmLists.get("Left")
    if right:
        VolumeControl(right,drawBar=True,drawPer=True)
    elif left:
        VolumeControl(left,drawBar=True,drawPer=True)
    
        
    cTime=time.time()
    fps= 1/(cTime-pTime)
    pTime=cTime
    cv.putText(frame,str(int(fps)),(10,30),cv.FONT_HERSHEY_PLAIN,2,(255,0,255),3)
    cv.imshow('Video',frame)
    cv.waitKey(1)


