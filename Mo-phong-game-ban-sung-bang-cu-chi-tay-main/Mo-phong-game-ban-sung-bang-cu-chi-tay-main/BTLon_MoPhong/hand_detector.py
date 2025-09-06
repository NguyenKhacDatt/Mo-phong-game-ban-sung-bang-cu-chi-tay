import cv2
import mediapipe as mp
import math

# Khởi tạo MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

def detect_hand(frame, screen_width, screen_height):
    """
    Phát hiện tay từ frame webcam.
    Trả về: crosshair_x, crosshair_y, is_shooting (True nếu chạm ngón trỏ-ngón cái).
    """
    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    crosshair_x = screen_width // 2
    crosshair_y = screen_height // 2
    is_shooting = False

    if results.multi_hand_landmarks:
        hand_landmarks = results.multi_hand_landmarks[0]
        mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
        
        index_tip = hand_landmarks.landmark[8]
        crosshair_x = int(index_tip.x * screen_width)
        crosshair_y = int(index_tip.y * screen_height)
        crosshair_x = max(0, min(crosshair_x, screen_width))
        crosshair_y = max(0, min(crosshair_y, screen_height))
        
        thumb_tip = hand_landmarks.landmark[4]
        index_x, index_y = index_tip.x, index_tip.y
        thumb_x, thumb_y = thumb_tip.x, thumb_tip.y
        distance = math.sqrt((index_x - thumb_x)**2 + (index_y - thumb_y)**2)
        if distance < 0.05:
            is_shooting = True

    return crosshair_x, crosshair_y, is_shooting, frame