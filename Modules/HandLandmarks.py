import cv2 as cv
import mediapipe as mp

class handDedector():
    def __init__(self, mode=False, maxHands=2, detCon=0.5, trackCon=0.5):
        self.mode = mode
        self.maxHands = maxHands
        self.detectionCon = detCon
        self.trackCon = trackCon
        
        self.mpHands = mp.solutions.hands
        self.hands = mp.solutions.hands.Hands(
            static_image_mode=False,
            max_num_hands=self.maxHands,
            min_detection_confidence=self.detectionCon,
            min_tracking_confidence=self.trackCon,
            model_complexity=1
        )
        self.mpDraw = mp.solutions.drawing_utils
    def findPositions(self, frame, draw=True): 
        hands_detected = {}
        imgRGB = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
        self.result = self.hands.process(imgRGB)
        
        if not self.result.multi_hand_landmarks:
            return frame,hands_detected

        h, w, _ = frame.shape

        for handLms, handLabel in zip(self.result.multi_hand_landmarks, self.result.multi_handedness):
            if draw:
                self.mpDraw.draw_landmarks(frame, handLms, self.mpHands.HAND_CONNECTIONS)
                
            label = handLabel.classification[0].label 
            hand_positions = []
            
            for id, lm in enumerate(handLms.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)
                hand_positions.append((id, cx, cy))
            hands_detected[label] = hand_positions
        
        return frame,hands_detected