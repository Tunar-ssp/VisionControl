import cv2 as cv
import time
import mediapipe as mp


class FaceMeshDetector():
    def  __init__(self,staticMode=False,maxFaces=2,minDetCon=0.5,minTrackCon=0.5,drawingSpecThick=1,drawingSpecCircleRadius=1):
        self.staticMode=staticMode
        self.maxFaces=maxFaces
        self.minDetCon=minDetCon
        self.minTrackCon=minTrackCon
        self.drawingSpecThick=drawingSpecThick
        self.drawingSpecCircleRadius=drawingSpecCircleRadius

        self.mpDraw=mp.solutions.drawing_utils
        self.mpFaceMesh=mp.solutions.face_mesh
        self.DrawSpec = self.mpDraw.DrawingSpec(
            color=(255, 0, 255),
            thickness=self.drawingSpecThick,
            circle_radius=self.drawingSpecCircleRadius
        )

        self.faceMesh=self.mpFaceMesh.FaceMesh(
            static_image_mode=self.staticMode,
            max_num_faces=self.maxFaces,
            refine_landmarks=True,
            min_detection_confidence=self.minDetCon,
            min_tracking_confidence=self.minTrackCon
        )
    def FaceMeshFind(self,frame,Draw=True,drawSpec=False):
        imgRGB=cv.cvtColor(frame,cv.COLOR_BGR2RGB)
        results=self.faceMesh.process(imgRGB)
        faces=[]
        if results.multi_face_landmarks:
            for self.faceLM in results.multi_face_landmarks:
                if Draw:
                    if drawSpec:
                        self.mpDraw.draw_landmarks(frame,self.faceLM,self.mpFaceMesh.FACEMESH_CONTOURS,self.DrawSpec,self.DrawSpec)
                    else:
                        self.mpDraw.draw_landmarks(frame,self.faceLM,self.mpFaceMesh.FACEMESH_CONTOURS)
                face=[]
                for id,  lm in enumerate(self.faceLM.landmark):
                    ih,iw,ic=frame.shape
                    
                    x,y=int(lm.x*iw) , int(lm.y*ih)
                    # cv.putText(frame,str(id),(x,y),cv.FONT_HERSHEY_PLAIN,0.2,(255,0,255),1)
                    face.append((id,x,y))
                faces.append(face)
        
        
        
        return frame,faces


    




  

def main():
    video=cv.VideoCapture(0)
    pTime=0
    FACEMESG=FaceMeshDetector()
    while True:
        success, frame=video.read()
        frame,faces=FACEMESG.FaceMeshFind(frame)#,drawSpec=False,Draw=False)
        print(faces)
        cTime=time.time()
        fps=1/(cTime-pTime)
        pTime=cTime
        cv.putText(frame,f'Fps:{int(fps)}',(10,30),cv.FONT_HERSHEY_PLAIN,2,(255,0,255),2)
        cv.imshow('Video',frame)
        cv.waitKey(10)






if __name__=="__main__":
    main()
