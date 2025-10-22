import cv2
from handtrackmodule import handDetector
import numpy as np
import pygame
import time

pygame.mixer.init()

cap = cv2.VideoCapture(0)
cap.set(3, 1920)
cap.set(4, 1080)

x = [300,245,200,170,145,130,112,103,93,87,80,75,70,67,62,59,57]
y = [20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95,100]
coeff = np.polyfit(x, y, 2)

detector = handDetector()

base_drum = pygame.mixer.Sound(r'D:\projects\music band\sounds\base drum.mp3')
base_drum.set_volume(1)
crash_cymbal = pygame.mixer.Sound(r'D:\projects\music band\sounds\crash cymbal.mp3')
floor_tom_drum = pygame.mixer.Sound(r'D:\projects\music band\sounds\floor tom drum.mp3')
ride_cymbal = pygame.mixer.Sound(r'D:\projects\music band\sounds\ride cymbal.mp3')
snare_drum = pygame.mixer.Sound(r'D:\projects\music band\sounds\snare drum.mp3')

# --- Timing for cooldown ---
left_last_play_time = 0
right_last_play_time = 0
cooldown = 0.5

# --- State of each drum for visual feedback ---
drum_hit_times = {name: 0 for name in ["tl", "tr", "bl", "center", "br"]}

# --- Colors for each drum ---
DRUM_COLORS = {
    "tl": (255, 180, 50),
    "tr": (50, 200, 255),
    "bl": (255, 100, 150),
    "center": (100, 255, 100),
    "br": (200, 100, 255)
}

def draw_glowing_circle(img, center, radius, color, intensity=0.6):
    """Draws a nice glowing drum using gradient transparency."""
    overlay = np.zeros_like(img, dtype=np.uint8)
    glow_radius = int(radius * 1.6)

    for r in range(glow_radius, radius, -6):
        alpha = (glow_radius - r) / glow_radius * intensity
        cv2.circle(overlay, center, r, color, -1)
        img = cv2.addWeighted(overlay, alpha, img, 1, 0)

    cv2.circle(img, center, radius, color, 4)
    cv2.circle(img, center, radius - 5, (255, 255, 255), 2)
    return img


def create_drum_set_figure(img):
    h, w, _ = img.shape
    base_y = int(h * 0.75)
    center_x = int(w / 2)

    drums = {
        "tl": (center_x-200, base_y-350),
        "tr": (center_x+200, base_y-350),
        "bl": (center_x-400, base_y),
        "center": (center_x, base_y),
        "br": (center_x+400, base_y)
    }

    for name, center in drums.items():
        color = DRUM_COLORS[name]
        radius = 120
        time_since_hit = time.time() - drum_hit_times[name]
        if time_since_hit < 0.4:  # drum recently hit → pulse effect
            pulse = 1 + 0.15 * np.sin(time_since_hit * 20)
            color = tuple(min(255, int(c * 1.4)) for c in color)
            radius = int(radius * pulse)
        img = draw_glowing_circle(img, center, radius, color)

    return img, drums


def play_drum_if_hit(img, bbox, drums, hand_side):
    """Check if hand overlaps a drum and play sound with visual update."""
    x_min, y_min, x_max, y_max = bbox
    played = None

    for name, (cx, cy) in drums.items():
        if x_min < cx < x_max and y_min < cy < y_max:
            played = name
            drum_hit_times[name] = time.time()
            if name == "tl": crash_cymbal.play()
            elif name == "tr": ride_cymbal.play()
            elif name == "bl": snare_drum.play()
            elif name == "center": base_drum.play()
            elif name == "br": floor_tom_drum.play()
            break
    return played


while True:
    success, img = cap.read()
    if not success:
        break
    img = cv2.flip(img, 1)

    img = detector.findHands(img, draw=False)
    drum_img, drums = create_drum_set_figure(img)

    lmlist, bbox = detector.findPosition(img, draw=False)

    if len(lmlist) == 2:
        x1_left, y1_left = lmlist[0][5][1:]
        x2_left, y2_left = lmlist[0][17][1:]
        distance1 = int(((y2_left - y1_left)**2 + (x2_left - x1_left)**2) ** 0.5)
        A, B, C = coeff
        distanceCM1 = A * distance1**2 + B * distance1 + C

        x1_right, y1_right = lmlist[1][5][1:]
        x2_right, y2_right = lmlist[1][17][1:]
        distance2 = int(((y2_right - y1_right)**2 + (x2_right - x1_right)**2) ** 0.5)
        distanceCM2 = A * distance2**2 + B * distance2 + C

        current_time = time.time()

        # Left hand
        if distanceCM1 < 40 and current_time - left_last_play_time > cooldown:
            play_drum_if_hit(img, bbox[0], drums, "left")
            left_last_play_time = current_time

        # Right hand
        if distanceCM2 < 40 and current_time - right_last_play_time > cooldown:
            play_drum_if_hit(img, bbox[1], drums, "right")
            right_last_play_time = current_time

    cv2.imshow("Virtual Drum Set", drum_img)

    if cv2.waitKey(30) == 27:
        break

cap.release()
cv2.destroyAllWindows()
