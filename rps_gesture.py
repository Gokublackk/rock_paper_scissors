import cv2
import mediapipe as mp
import urllib.request
import os
import random
import time

# New MediaPipe Tasks API
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# Download model if not present
model_path = 'hand_landmarker.task'
if not os.path.exists(model_path):
    print("Downloading hand landmarker model...")
    urllib.request.urlretrieve(
        "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task",
        model_path
    )

# Setup Hand Landmarker
BaseOptions = python.BaseOptions
HandLandmarker = vision.HandLandmarker
HandLandmarkerOptions = vision.HandLandmarkerOptions
VisionRunningMode = vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=model_path),
    running_mode=VisionRunningMode.VIDEO,
    num_hands=1,
    min_hand_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# Gesture detection function (same logic)
def detect_gesture(landmarks):
    if not landmarks:
        return None
    
    landmark = landmarks[0]  # First hand
    tips = [4, 8, 12, 16, 20]  # Thumb, Index, Middle, Ring, Pinky tips
    pips = [2, 6, 10, 14, 18]  # PIP joints
    
    open_fingers = 0
    for i in range(1, 5):  # Index to pinky
        if landmark[tips[i]].y < landmark[pips[i]].y:
            open_fingers += 1
    
    # Thumb open? (horizontal check)
    thumb_open = (landmark[4].x < landmark[3].x) if landmark[5].x > landmark[17].x else (landmark[4].x > landmark[3].x)
    
    if open_fingers == 0:  # Fist
        return "rock"
    elif open_fingers == 4 and thumb_open:  # Open palm
        return "paper"
    elif open_fingers == 2 and not thumb_open:  # Victory sign
        # Extra check for proper scissors
        if landmark[8].y < landmark[6].y and landmark[12].y < landmark[10].y:
            return "scissors"
    
    return None

# Main game
import cv2
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)  # This forces DirectShow, works for 99% of Windows webcams
user_score = 0
computer_score = 0
choices = ["rock", "paper", "scissors"]
emojis = {"rock": "✊", "paper": "✋", "scissors": "✌️"}
messages = {
    "win": ["You crushed it! ✅", "Perfect paper cover! 📄", "Scissors snip snip! ✂️"],
    "lose": ["Rock smash! 💥", "Paper wrap trap! 🪤", "Scissors got cut! 😅"],
    "tie": "Tie! Mind sync! 🤝"
}

with HandLandmarker.create_from_options(options) as landmarker:
    print("Fantastic Rock-Paper-Scissors Gesture Edition!")
    print("Show your hand clearly during the 3-second countdown.")
    print("First to 3 wins! Press 'q' to quit anytime.\n")
    
    while user_score < 3 and computer_score < 3:
        start_time = time.time()
        gesture = None
        
        while time.time() - start_time < 3:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Flip for selfie view
            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
            
            timestamp_ms = int(time.time() * 1000)
            result = landmarker.detect_for_video(mp_image, timestamp_ms)
            
            if result.hand_landmarks:
                landmarks = result.hand_landmarks
                # Draw landmarks
                for hand_landmarks in landmarks:
                    for lm in hand_landmarks:
                        x = int(lm.x * frame.shape[1])
                        y = int(lm.y * frame.shape[0])
                        cv2.circle(frame, (x, y), 5, (0, 255, 0), -1)
                
                gesture = detect_gesture(result.hand_landmarks)
                if gesture:
                    cv2.putText(frame, f"{gesture.upper()} {emojis[gesture]}", (10, 50),
                                cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
            
            # Countdown
            remaining = max(0, int(3 - (time.time() - start_time)))
            cv2.putText(frame, f"Get Ready! {remaining}", (10, 100),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 0, 0), 3)
            
            cv2.imshow("Epic RPS - Hand Gesture Battle!", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                cap.release()
                cv2.destroyAllWindows()
                exit()
        
        if gesture is None:
            print("No clear gesture detected! Try again.\n")
            continue
        
        computer_choice = random.choice(choices)
        print(f"You: {gesture.upper()} {emojis[gesture]} | Computer: {computer_choice.upper()} {emojis[computer_choice]}")
        
        if gesture == computer_choice:
            print(messages["tie"] + "\n")
        elif (gesture == "rock" and computer_choice == "scissors") or \
             (gesture == "paper" and computer_choice == "rock") or \
             (gesture == "scissors" and computer_choice == "paper"):
            print(random.choice(messages["win"]) + "\n")
            user_score += 1
        else:
            print(random.choice(messages["lose"]) + "\n")
            computer_score += 1
        
        print(f"Score → You: {user_score} | Computer: {computer_score}\n")

    if user_score == 3:
        print("YOU ARE THE CHAMPION! 🎉🏆")
    else:
        print("Computer wins... but rematch anytime! 🤖")

cap.release()
cv2.destroyAllWindows()