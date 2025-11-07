import cv2 as cv 
import mediapipe as mp
import time

class handDedector():
    def __init__(self,mode=False,maxHands=2,detCon=0.5,trackCon=0.5):
        self.mode=mode
        self.maxHands = maxHands
        self.detectionCon=detCon
        self.trackCon=trackCon
        
        self.mpHands =mp.solutions.hands
        self.hands = self.mpHands.Hands(
            static_image_mode=self.mode,
            max_num_hands=self.maxHands,
            min_detection_confidence=self.detectionCon,
            min_tracking_confidence=self.trackCon
        )

        self.mpDraw= mp.solutions.drawing_utils

    def findHands(self,frame,draw=True):
        imgRGB=cv.cvtColor(frame,cv.COLOR_BGR2RGB)
        self.result = self.hands.process(imgRGB)
        # print(result.multi_hand_landmarks)
        if draw:
            if self.result.multi_hand_landmarks:
                for handLms in self.result.multi_hand_landmarks:
                    self.mpDraw.draw_landmarks(frame,handLms,self.mpHands.HAND_CONNECTIONS)
        return frame
    
    def findPositions(self, frame):
        hands_detected = {}
        if not self.result.multi_hand_landmarks:
            return hands_detected

        h, w, _ = frame.shape


        for handLms, handLabel in zip(self.result.multi_hand_landmarks, self.result.multi_handedness):
            
            label = handLabel.classification[0].label 
            hand_positions = []
            # print(label)
            for id, lm in enumerate(handLms.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)
                hand_positions.append((id, cx, cy))
            hands_detected[label] = hand_positions
        
        return hands_detected


def main():
    
    pTime=0
    cTime=0

    cap= cv.VideoCapture(0)
    detector=handDedector()
    

    while True:
        success , frame = cap.read()
        frame = cv.flip(frame, 1)
        
        frame = detector.findHands(frame)
        lmList=detector.findPositions(frame)
        # print(f'lmList:{lmList}s')
        # if len(lmList)!=0:
        #     print(lmList[8])
        cTime=time.time()
        fps=1/(cTime-pTime) 
        pTime=cTime
        

        cv.putText(frame, str(int((fps))), (10,70) ,cv.FONT_HERSHEY_PLAIN,3,(255,0,255),3)
        
        
        cv.imshow('frame',frame)
        cv.waitKey(1)

if __name__ == "__main__":
    main()