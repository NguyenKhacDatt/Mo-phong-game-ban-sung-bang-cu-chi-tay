import cv2
import pygame
import os
import mediapipe as mp
from game import Game

# Khởi tạo Pygame
pygame.init()
pygame.mixer.init()
print("Pygame initialized successfully")

# Cửa sổ game
screen_width, screen_height = 800, 600
try:
    screen = pygame.display.set_mode((screen_width, screen_height))
    pygame.display.set_caption("Bird Shooting Game")
    print("Game window created successfully")
except Exception as e:
    print(f"Lỗi khởi tạo cửa sổ game: {e}")
    pygame.quit()
    exit()

# Khởi tạo MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

# Biến mượt crosshair
crosshair_history = []
smooth_factor = 15  # Giữ 15 để mượt, giảm rung

# Tải asset với kiểm tra lỗi
asset_path = os.path.join(os.getcwd(), 'assets')
print(f"Asset path: {asset_path}")
def load_image(file_name):
    file_path = os.path.join(asset_path, file_name)
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Không tìm thấy file: {file_path}")
    return pygame.image.load(file_path)

try:
    forest_bg = load_image('forest.png')
    sky_bg = load_image('sky.png')
    clouds_bg = load_image('clouds.png')
    bird_img = load_image('bird.png')
    bird_img = pygame.transform.scale(bird_img, (80, 80))
    hit_sound = pygame.mixer.Sound(os.path.join(asset_path, 'hit.wav'))
    print("All assets loaded successfully")
except (FileNotFoundError, pygame.error) as e:
    print(f"Lỗi tải asset: {e}. Vui lòng kiểm tra thư mục assets/.")
    pygame.quit()
    exit()

# Asset cho game
assets = {
    'forest_bg': forest_bg,
    'sky_bg': sky_bg,
    'clouds_bg': clouds_bg,
    'bird_img': bird_img,
    'hit_sound': hit_sound
}

# Khởi tạo game
try:
    game = Game(screen, assets)
    print("Game initialized successfully")
except Exception as e:
    print(f"Lỗi khởi tạo Game: {e}")
    pygame.quit()
    exit()

# Mở webcam
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Lỗi: Không mở được webcam")
    pygame.quit()
    exit()
print("Webcam opened successfully")

# Clock và vòng lặp chính
clock = pygame.time.Clock()
running = True

while running:
    current_time = pygame.time.get_ticks()
    
    # Xử lý sự kiện Pygame
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Đọc frame từ webcam
    success, frame = cap.read()
    if not success:
        print("Lỗi: Không đọc được frame")
        break
    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    # Phát hiện cử chỉ tay
    crosshair_x, crosshair_y = screen_width // 2, screen_height // 2
    is_shooting = False
    if results.multi_hand_landmarks:
        hand_landmarks = results.multi_hand_landmarks[0]
        mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
        
        # Crosshair theo ngón trỏ
        index_tip = hand_landmarks.landmark[8]
        temp_x = int(index_tip.x * screen_width)
        temp_y = int(index_tip.y * screen_height)
        temp_x = max(0, min(temp_x, screen_width))
        temp_y = max(0, min(temp_y, screen_height))
        
        # Mượt crosshair
        crosshair_history.append((temp_x, temp_y))
        if len(crosshair_history) > smooth_factor:
            crosshair_history.pop(0)
        crosshair_x = sum(x for x, y in crosshair_history) // len(crosshair_history)
        crosshair_y = sum(y for x, y in crosshair_history) // len(crosshair_history)
        
        # Bắn: Nắm bàn tay (tất cả ngón tay gập vào)
        wrist = hand_landmarks.landmark[9]
        finger_tips = [hand_landmarks.landmark[i] for i in [8, 12, 16, 20]]  # Ngón trỏ, giữa, nhẫn, út
        all_fingers_folded = all(finger.y > wrist.y for finger in finger_tips)
        print(f"Finger tips y: {[finger.y for finger in finger_tips]}, Wrist y: {wrist.y}")  # Debug
        if all_fingers_folded:
            is_shooting = True
            print("Shooting gesture (all fingers folded) detected")  # Debug

    # Cập nhật game
    try:
        game.update(crosshair_x, crosshair_y, is_shooting, current_time)
        print("Game updated")
    except Exception as e:
        print(f"Lỗi cập nhật game: {e}")
        break

    # Vẽ game
    try:
        game_over = game.draw(crosshair_x, crosshair_y)
        print("Frame drawn")
    except Exception as e:
        print(f"Lỗi vẽ game: {e}")
        break

    # Hiển thị webcam
    cv2.imshow("Camera", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        running = False

    clock.tick(60)

    if game_over:
        running = False

# Giải phóng tài nguyên
cap.release()
cv2.destroyAllWindows()
pygame.quit()
print("Program terminated")