import cv2
import mediapipe as mp
import pyautogui

# Set PyAutoGUI failsafe and pause
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.0  # Removes delay between key actions for fast game response

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7,
    max_num_hands=1
)
mp_draw = mp.solutions.drawing_utils

# Open Webcam
cap = cv2.VideoCapture(0)

# Track key states to prevent spamming keyDown/keyUp
gas_pressed = False
brake_pressed = False

print("Starting Hill Climb Racing Gesture Controller...")
print("Controls:")
print(" - 1 Finger (Index): GAS (Right Arrow)")
print(" - 2 Fingers (Index + Middle): BRAKE (Left Arrow)")
print(" - Neutral/Other: RELEASE ALL")
print("Press 'q' in the camera window to exit.")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Flip frame horizontally for intuitive mirroring
    frame = cv2.flip(frame, 1)
    h, w, c = frame.shape
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    results = hands.process(rgb)

    current_action = "NEUTRAL"

    if results.multi_hand_landmarks:
        for hand in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand, mp_hands.HAND_CONNECTIONS)

            # Check open/closed state for key fingers
            # Tip landmark y < PIP landmark y means finger is extended UP
            index_open = hand.landmark[8].y < hand.landmark[6].y
            middle_open = hand.landmark[12].y < hand.landmark[10].y
            ring_open = hand.landmark[16].y < hand.landmark[14].y
            pinky_open = hand.landmark[20].y < hand.landmark[18].y

            # Count extended fingers (excluding thumb for stability)
            extended_fingers = [index_open, middle_open, ring_open, pinky_open]

            # GESTURE 1: Only Index Finger Up -> GAS (Accelerate / Tilt Right)
            if index_open and not middle_open and not ring_open and not pinky_open:
                current_action = "GAS"
                if not gas_pressed:
                    pyautogui.keyDown('right')
                    gas_pressed = True
                if brake_pressed:
                    pyautogui.keyUp('left')
                    brake_pressed = False

            # GESTURE 2: Index + Middle Finger Up -> BRAKE (Brake / Tilt Left)
            elif index_open and middle_open and not ring_open and not pinky_open:
                current_action = "BRAKE"
                if not brake_pressed:
                    pyautogui.keyDown('left')
                    brake_pressed = True
                if gas_pressed:
                    pyautogui.keyUp('right')
                    gas_pressed = False

            # OTHER / NEUTRAL: Release both keys
            else:
                if gas_pressed:
                    pyautogui.keyUp('right')
                    gas_pressed = False
                if brake_pressed:
                    pyautogui.keyUp('left')
                    brake_pressed = False

    else:
        # Hand lost: release all controls for safety
        if gas_pressed:
            pyautogui.keyUp('right')
            gas_pressed = False
        if brake_pressed:
            pyautogui.keyUp('left')
            brake_pressed = False

    # Visual HUD Overlay
    color = (0, 255, 0) if current_action == "GAS" else (0, 0, 255) if current_action == "BRAKE" else (255, 255, 255)
    cv2.putText(frame, f"ACTION: {current_action}", (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.2, color, 3)

    cv2.imshow("Hill Climb Racing Controller", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Clean up keys on exit
if gas_pressed:
    pyautogui.keyUp('right')
if brake_pressed:
    pyautogui.keyUp('left')

cap.release()
cv2.destroyAllWindows()