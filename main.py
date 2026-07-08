import cv2

from config import CAMERA_ID, CAMERA_WIDTH, CAMERA_HEIGHT
from keyboard_ui import create_keyboard, draw_keyboard
from hand_tracker import HandTracker
from keyboard_controller import KeyboardController
from mouse_controller import MouseController


cap = cv2.VideoCapture(CAMERA_ID)
if not cap.isOpened():
    print("Camera could not be opened!")
    exit()

print("Camera opened successfully")
cap.set(3, CAMERA_WIDTH)
cap.set(4, CAMERA_HEIGHT)

tracker = HandTracker()

buttons = create_keyboard()

keyboard = KeyboardController()
mouse = MouseController()

hover_button = None

while True:

    success, img = cap.read()

    if not success:
        break

    img = cv2.flip(img, 1)

    hands = tracker.findHands(img)

    hover_button = None

    keyboard_pinch = False

    mouse_pinch = False

    h, w, _ = img.shape

    if hands:

        for hand in hands:

            x, y = tracker.getIndexFinger(hand)

            pinching = tracker.isPinching(hand)

            # -----------------------------
            # RIGHT HAND → KEYBOARD
            # -----------------------------

            if hand["label"] == "Right":

                for button in buttons:

                    bx, by = button.pos
                    bw, bh = button.size

                    if bx <= x <= bx + bw and by <= y <= by + bh:

                        hover_button = button

                        if pinching:

                            keyboard.press(button.text)
                            keyboard_pinch = True

                        break

            # -----------------------------
            # LEFT HAND → MOUSE
            # -----------------------------

            else:

                mouse.move(x, y, w, h)

                if pinching:

                    mouse.leftClick()
                    mouse_pinch = True

    if not keyboard_pinch:
        keyboard.release()

    if not mouse_pinch:
        mouse.release()

    draw_keyboard(img, buttons, hover_button)

    cv2.imshow("Virtual Keyboard", img)

    key = cv2.waitKey(1)

    if key == 27:
        break

cap.release()

cv2.destroyAllWindows()