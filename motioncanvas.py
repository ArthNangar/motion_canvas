import cv2
import mediapipe as mp
import numpy as np
from collections import deque

cap = cv2.VideoCapture(0)

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6
)

canvas = None
BRUSH_SIZE = 8
ERASER_SIZE = 40

SMOOTHING_WINDOW = 5
points_buffer = deque(maxlen=SMOOTHING_WINDOW)
prev_sx, prev_sy = None, None

def smooth_point(x, y):
    points_buffer.append((x, y))
    sx = int(sum(p[0] for p in points_buffer) / len(points_buffer))
    sy = int(sum(p[1] for p in points_buffer) / len(points_buffer))
    return sx, sy

def reset_stroke():
    global prev_sx, prev_sy
    points_buffer.clear()
    prev_sx, prev_sy = None, None

colors = [
    (0, 0, 255),     # Red
    (255, 0, 0),     # Blue
    (0, 255, 0),     # Green
    (0, 255, 255),   # Yellow
    (0, 0, 0)        # Eraser
]

color_names = ["RED", "BLUE", "GREEN", "YELLOW", "ERASER"]
current_color = colors[0]

# Background modes: 0 = Camera, 1 = Whiteboard, 2 = Darkboard
bg_mode = 0
bg_mode_names = ["CAMERA", "WHITEBOARD", "DARKBOARD"]

WINDOW_NAME = "MotionCanvas"

cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
cv2.setWindowProperty(WINDOW_NAME, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
is_fullscreen = True

def fingers_up(hand):
    index_up = hand.landmark[8].y < hand.landmark[6].y
    middle_up = hand.landmark[12].y < hand.landmark[10].y
    return index_up, middle_up

def draw_palette(img):
    h, w, _ = img.shape
    box_w = w // len(colors)

    for i, col in enumerate(colors):
        x1 = i * box_w
        x2 = (i + 1) * box_w
        cv2.rectangle(img, (x1, 0), (x2, 60), col, -1)

        txt_color = (255, 255, 255) if col == (0, 0, 0) else (0, 0, 0)
        cv2.putText(img, color_names[i], (x1 + 10, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, txt_color, 2)

def overlay_canvas(base, canvas_layer):
    """
    Overlay non-black pixels from canvas_layer onto base.
    Black pixels are treated as transparent.
    """
    gray = cv2.cvtColor(canvas_layer, cv2.COLOR_BGR2GRAY)
    _, mask = cv2.threshold(gray, 20, 255, cv2.THRESH_BINARY)
    mask_bgr = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
    inv = cv2.bitwise_not(mask_bgr)

    base_bg = cv2.bitwise_and(base, inv)
    canvas_fg = cv2.bitwise_and(canvas_layer, mask_bgr)
    return cv2.bitwise_or(base_bg, canvas_fg)

while True:
    success, frame = cap.read()
    if not success:
        break

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape

    if canvas is None:
        canvas = np.zeros((h, w, 3), dtype=np.uint8)

    if bg_mode == 0:
        base = frame.copy()  # For Camera mode
    elif bg_mode == 1:
        base = np.full((h, w, 3), 255, dtype=np.uint8)  # For Whiteboard mode
    else:
        base = np.full((h, w, 3), 30, dtype=np.uint8)   # For Darkboard mode

    draw_palette(base)

    # Hand detection uses the real frame for tracking
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    mode = "NONE"

    if results.multi_hand_landmarks:
        for hand in results.multi_hand_landmarks:
            # Landmarks drawn on base so they are visible in all modes
            mp_draw.draw_landmarks(base, hand, mp_hands.HAND_CONNECTIONS)

            index_up, middle_up = fingers_up(hand)

            x = int(hand.landmark[8].x * w)
            y = int(hand.landmark[8].y * h)

            if index_up and middle_up:
                mode = "SELECT"
                reset_stroke()

                if y < 60:
                    box_w = w // len(colors)
                    idx = x // box_w
                    if 0 <= idx < len(colors):
                        current_color = colors[idx]

                cv2.circle(base, (x, y), 15, current_color, cv2.FILLED)

            elif index_up and not middle_up:
                mode = "DRAW"

                sx, sy = smooth_point(x, y)
                cv2.circle(base, (sx, sy), 10, current_color, cv2.FILLED)

                thickness = ERASER_SIZE if current_color == (0, 0, 0) else BRUSH_SIZE

                if prev_sx is None or prev_sy is None:
                    prev_sx, prev_sy = sx, sy

                cv2.line(canvas, (prev_sx, prev_sy), (sx, sy), current_color, thickness)
                prev_sx, prev_sy = sx, sy

            else:
                reset_stroke()
    else:
        reset_stroke()

    output = overlay_canvas(base, canvas)

    cv2.putText(output, f"Mode: {mode}", (10, h - 60),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

    cv2.putText(output, f"Background: {bg_mode_names[bg_mode]} (B to change)", (10, h - 25),
                cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2)

    cv2.putText(output,
                "Index: Draw | Index+Middle: Select | C: Clear | B: BG Mode | F: Fullscreen | Q: Quit",
                (10, h - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)

    cv2.imshow(WINDOW_NAME, output)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('c'):
        canvas = np.zeros((h, w, 3), dtype=np.uint8)
        reset_stroke()

    elif key == ord('b'):
        bg_mode = (bg_mode + 1) % 3

    elif key == ord('f'):
        is_fullscreen = not is_fullscreen
        mode_flag = cv2.WINDOW_FULLSCREEN if is_fullscreen else cv2.WINDOW_NORMAL
        cv2.setWindowProperty(WINDOW_NAME, cv2.WND_PROP_FULLSCREEN, mode_flag)

    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
