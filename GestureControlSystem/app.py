import cv2
import mediapipe as mp
import numpy as np
import math

# Audio Core Infrastructure (Windows Multi-Media API Engine)
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume, ISimpleAudioVolume

# =====================================================================
# 1. INITIALIZE DEEP LEARNING BACKBONE & AUDIO DRIVERS
# =====================================================================
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

# Track single hand optimized for high frame-rate processing
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

# Initialize Dual-Layer Audio Mixer Engine (Hardware + Software Session Sync)
hardware_volume_controller = None
try:
    # 1. Bind to physical master hardware speakers device
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    hardware_volume_controller = cast(interface, POINTER(IAudioEndpointVolume))
    
    # Check current system master level scalar state
    current_vol = hardware_volume_controller.GetMasterVolumeLevelScalar()
    print(f"[Success] Hybrid Audio Core Active! Master Volume: {int(current_vol * 100)}%")
except Exception as e:
    print(f"[Warning] Master volume driver unavailable: {e}")
    hardware_volume_controller = None

# Initialize Webcam Feed Capture Pipeline
cap = cv2.VideoCapture(0)

# FORCE MID-RESOLUTION FRAME CAPTURE MATRICES (Perfect Screen Balance)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 960)   # Set horizontal pixel width
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 540)  # Set vertical pixel height

if not cap.isOpened():
    print("[Error]: Hardware webcam index not detected.")
    exit()

# State variables for linear interpolation (smoothing) tracking
current_zoom = 1.0
target_zoom = 1.0

print("\n=======================================================")
print("🚀 SMART GESTURE INTERACTION ENGINE ONLINE")
print("=======================================================")
print("-> LEFT Half of Viewport  : Changes Master System & Recording Volume")
print("-> RIGHT Half of Viewport : Multiplies Live Camera Zoom Factor")
print("-> Press Keyboard Key [q] : Safely Terminate Application\n")

# =====================================================================
# 2. CORE ENGINE LOOP (FRAME CAPTURE & MATRIX PROCESSING)
# =====================================================================
while cap.isOpened():
    success, frame = cap.read()
    if not success:
        continue

    # Mirror video output horizontally for intuitive feedback configuration
    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape

    # Draw visual partition boundary lines mapping system states
    cv2.line(frame, (w // 2, 0), (w // 2, h), (120, 120, 120), 2)
    cv2.putText(frame, "VOLUME ZONE", (20, 40), cv2.FONT_HERSHEY_DUPLEX, 0.7, (255, 255, 0), 2)
    cv2.putText(frame, "ZOOM ZONE", (w // 2 + 20, 40), cv2.FONT_HERSHEY_DUPLEX, 0.7, (0, 255, 255), 2)

    # Convert BGR video array matrix to RGB color channels for Neural Inference
    rgb_matrix = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    inference_results = hands.process(rgb_matrix)

    active_system_state = "Idle"

    if inference_results.multi_hand_landmarks:
        for hand_landmarks in inference_results.multi_hand_landmarks:
            # Overlays 21 hand keypoint tracking skeletal wires
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Isolate normalized (0.0 - 1.0) landmark arrays
            thumb_tip = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
            index_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]

            # Scale normalized arrays to raw pixel window bounds
            tx, ty = int(thumb_tip.x * w), int(thumb_tip.y * h)
            ix, iy = int(index_tip.x * w), int(index_tip.y * h)

            # Compute tracking focal point midpoint matrix values
            mid_x, mid_y = (tx + ix) // 2, (ty + iy) // 2

            # Calculate precise Euclidean pixel distance space between fingers
            finger_distance = math.hypot(ix - tx, iy - ty)

            # Render tracking targets UI Overlay
            cv2.circle(frame, (tx, ty), 10, (180, 105, 255), cv2.FILLED)
            cv2.circle(frame, (ix, iy), 10, (180, 105, 255), cv2.FILLED)
            cv2.line(frame, (tx, ty), (ix, iy), (0, 255, 0), 2)
            cv2.circle(frame, (mid_x, mid_y), 6, (255, 255, 255), cv2.FILLED)

            # =========================================================
            # 3. SPATIAL LOGIC SUB-ROUTINES
            # =========================================================
            if mid_x < w // 2:
                # --- AUDIO MANIPULATION REGION ---
                active_system_state = "Volume Control Active"
                
                # Interpolate distances [25px - 180px] to Windows Volume range [0.0 - 1.0]
                hardware_vol_target = np.interp(finger_distance, [25, 180], [0.0, 1.0])
                hardware_vol_target = max(0.0, min(1.0, hardware_vol_target))
                
                # LAYER 1: Adjust Master Hardware Endpoint Slider
                if hardware_volume_controller:
                    try:
                        hardware_volume_controller.SetMasterVolumeLevelScalar(hardware_vol_target, None)
                    except Exception:
                        pass
                
                # LAYER 2: Force software application sessions to match (Updates Recording Streams)
                try:
                    software_sessions = AudioUtilities.GetAllSessions()
                    for session in software_sessions:
                        volume_layer = session.SimpleAudioVolume
                        if volume_layer:
                            volume_layer.SetMasterVolume(hardware_vol_target, None)
                except Exception:
                    pass
                
                # Render HUD Volume scale display elements
                ui_bar_height = np.interp(finger_distance, [25, 180], [400, 150])
                ui_percentage = np.interp(finger_distance, [25, 180], [0, 100])
                cv2.rectangle(frame, (40, 150), (70, 400), (0, 255, 0), 2)
                cv2.rectangle(frame, (40, int(ui_bar_height)), (70, 400), (0, 255, 0), cv2.FILLED)
                cv2.putText(frame, f"{int(ui_percentage)}%", (35, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
            else:
                # --- CAMERA REGION OF INTEREST (ROI) ZOOM REGION ---
                active_system_state = "Lens Zoom Active"
                
                # Map finger spacing threshold to digital image scaling matrix factors (1.0x to 4.5x)
                target_zoom = np.interp(finger_distance, [25, 180], [1.0, 4.5])
                target_zoom = max(1.0, min(4.5, target_zoom))
                
                # Capture current midpoint coordinates to bind target focal anchor
                zoom_focal_x, zoom_focal_y = mid_x, mid_y
                
                # Render HUD Zoom scale telemetry output
                cv2.putText(frame, f"Zoom: {target_zoom:.1f}x", (w - 150, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
                cv2.circle(frame, (zoom_focal_x, zoom_focal_y), 14, (0, 255, 255), 2)

    # Smooth step transition filter (LERP) prevents structural image stuttering 
    current_zoom = current_zoom + 0.30 * (target_zoom - current_zoom)

    # =====================================================================
    # 4. DIGITAL ZOOM BOUNDARY SPLICING MATRICES
    # =====================================================================
    if current_zoom > 1.0:
        # Calculate dynamic width/height constraints for crop slice coordinates
        slice_w, slice_h = int(w / current_zoom), int(h / current_zoom)
        
        # Fallback to absolute center coordinates if tracking data bounds are missing
        if 'zoom_focal_x' not in locals():
            zoom_focal_x, zoom_focal_y = w // 2, h // 2

        # Map out array index slicing coordinates centered on the hand track focal point
        y1 = max(0, zoom_focal_y - slice_h // 2)
        x1 = max(0, zoom_focal_x - slice_w // 2)
        y2 = min(h, y1 + slice_h)
        x2 = min(w, x1 + slice_w)
        
        # Correct boundary overflows if bounding window slips out of frame scope arrays
        if x2 == w: 
            x1 = w - slice_w
        if y2 == h: 
            y1 = h - slice_h
        if x1 < 0: 
            x1 = 0
        if y1 < 0: 
            y1 = 0

        # Extract target ROI array section from active image array sequence
        cropped_matrix_slice = frame[y1:y2, x1:x2]
        
        # Only resize if we have a valid crop
        if cropped_matrix_slice.size > 0:
            # Drop down interpolation mapping to bilinear scaling to reconstruct resolution bounds
            frame = cv2.resize(cropped_matrix_slice, (w, h), interpolation=cv2.INTER_LINEAR)

    # Render telemetry feedback data across window display
    cv2.putText(frame, f"Engine Status: {active_system_state}", (20, h - 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
    cv2.imshow("Hand Gesture Smart Control Dashboard", frame)

    # Listen for hardware keyboard buffer interrupt vector to shutdown safely
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Safely close file processing streaming channels and release memory buffers
cap.release()
cv2.destroyAllWindows()