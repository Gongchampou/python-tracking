# =============================================================================
# Hand-tracking demo: Multi-hand pinch-to-grab to move colored blocks
# Keys: N add block | R reset | Q quit
# Dependencies: opencv-python, mediapipe, numpy
# =============================================================================

import time
import math

# Import required libraries, handling potential import errors
try:
    import cv2
    import mediapipe as mp
    import numpy as np
except ImportError as e:
    print("Missing dependencies. Install with: pip install opencv-python mediapipe numpy")
    raise


# Define a function to calculate the Euclidean distance between two 2D points
def distance(p1, p2):
    """Euclidean distance between two 2D points (x, y)."""
    dx = p1[0] - p2[0]
    dy = p1[1] - p2[1]
    return math.hypot(dx, dy)


def inside_rect(pt, tl, br):
    """Return True if point pt is inside the axis-aligned rectangle [tl, br]."""
    return tl[0] <= pt[0] <= br[0] and tl[1] <= pt[1] <= br[1]


def main():
    """Run the webcam loop, detect hands, and let each hand grab/move blocks.

    Flow:
      1) Capture and mirror frame for natural interaction.
      2) Run MediaPipe Hands to get landmarks for up to 4 hands.
      3) For each hand, compute pinch (thumb-index) with hysteresis.
      4) If pinching, grab a block under the pointer and move it.
      5) Render blocks, hover outlines, and HUD.
    """
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    mp_hands = mp.solutions.hands
    mp_draw = mp.solutions.drawing_utils

    # MediaPipe Hands configuration
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=4,
        model_complexity=1,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
    )

    # Pinch hysteresis thresholds (ratio of thumb-index distance to hand size)
    # Lower pinch_on -> easier to start grabbing; higher pinch_off -> less accidental release
    pinch_on = 0.17
    pinch_off = 0.22
    grabbing_states = []  # per-hand boolean state (True while pinching)

    # Blocks setup
    block_size = 120
    blocks = None  # will be initialized once we know the frame size
    palette = [(0, 255, 0), (0, 200, 255), (255, 0, 0), (128, 0, 255), (255, 200, 0)]

    prev_time = time.time()
    fps = 0.0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        h, w = frame.shape[:2]

        # Lazy-init a starter row of blocks at screen center
        if blocks is None:
            cols = 3
            gap = block_size + 20
            cx = w // 2 - gap
            cy = h // 2
            blocks = [
                {"center": [cx + i * gap, cy], "size": block_size, "color": palette[i % len(palette)], "held_by": None}
                for i in range(cols)
            ]

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb)

        hands_info = []  # list of {"pointer": (x,y), "grabbing": bool} per hand
        if result.multi_hand_landmarks:
            # Process each visible hand
            for hi, hand_lms in enumerate(result.multi_hand_landmarks):
                lm_list = hand_lms.landmark

                xs = [lm.x for lm in lm_list]
                ys = [lm.y for lm in lm_list]
                min_x, max_x = min(xs), max(xs)
                min_y, max_y = min(ys), max(ys)
                bbox_w = (max_x - min_x) * w
                bbox_h = (max_y - min_y) * h
                hand_size = math.hypot(bbox_w, bbox_h) + 1e-6

                t_tip = (int(lm_list[4].x * w), int(lm_list[4].y * h))
                i_tip = (int(lm_list[8].x * w), int(lm_list[8].y * h))

                # Pinch = distance between thumb tip (4) and index tip (8)
                pinch_dist = distance(t_tip, i_tip)
                pinch_ratio = pinch_dist / hand_size

                if hi >= len(grabbing_states):
                    grabbing_states.extend([False] * (hi - len(grabbing_states) + 1))

                # Hysteresis: once grabbing, require larger gap to release
                if grabbing_states[hi]:
                    if pinch_ratio > pinch_off:
                        grabbing_states[hi] = False
                else:
                    if pinch_ratio < pinch_on:
                        grabbing_states[hi] = True

                if grabbing_states[hi]:
                    pointer = ((t_tip[0] + i_tip[0]) // 2, (t_tip[1] + i_tip[1]) // 2)
                else:
                    pointer = i_tip

                hands_info.append({"pointer": pointer, "grabbing": grabbing_states[hi]})

                mp_draw.draw_landmarks(
                    frame,
                    hand_lms,
                    mp_hands.HAND_CONNECTIONS,
                    mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                    mp_draw.DrawingSpec(color=(0, 128, 255), thickness=2),
                )

        # Compute top-left and bottom-right corners for a block
        def rect_for(b):
            cx, cy = b["center"]
            s = b["size"]
            return (int(cx - s // 2), int(cy - s // 2)), (int(cx + s // 2), int(cy + s // 2))

        # Release blocks if their holding hand disappeared or opened
        for b in blocks:
            hb = b["held_by"]
            if hb is not None:
                if hb >= len(hands_info) or not hands_info[hb]["grabbing"]:
                    b["held_by"] = None

        # For each hand: draw pointer and assign/move held block
        for hi, info in enumerate(hands_info):
            p = info["pointer"]
            cv2.circle(frame, p, 8, (255, 255, 255), -1)
            cv2.circle(frame, p, 14, (60, 60, 60), 2)

            if info["grabbing"]:
                held_index = None
                for bi, bb in enumerate(blocks):
                    if bb["held_by"] == hi:
                        held_index = bi
                        break
                if held_index is None:
                    best = None  # choose nearest block among those under pointer
                    for bi, bb in enumerate(blocks):
                        if bb["held_by"] is None:
                            tl, br = rect_for(bb)
                            if inside_rect(p, tl, br):
                                d = distance(p, bb["center"])
                                if best is None or d < best[0]:
                                    best = (d, bi)
                    if best is not None:
                        blocks[best[1]]["held_by"] = hi
                        held_index = best[1]

                if held_index is not None:
                    cx = int(np.clip(p[0], block_size // 2, w - block_size // 2))
                    cy = int(np.clip(p[1], block_size // 2, h - block_size // 2))
                    blocks[held_index]["center"] = [cx, cy]

        # Draw blocks (red when held), and outline if an open hand hovers over
        for bi, b in enumerate(blocks):
            tl, br = rect_for(b)
            color = (0, 0, 255) if b["held_by"] is not None else b["color"]
            cv2.rectangle(frame, tl, br, color, -1)
            cv2.rectangle(frame, tl, br, (40, 40, 40), 2)

            hover = False
            for hi, info in enumerate(hands_info):
                if not info["grabbing"] and inside_rect(info["pointer"], tl, br):
                    hover = True
                    break
            if hover and b["held_by"] is None:
                cv2.rectangle(frame, tl, br, (0, 200, 255), 3)

        now = time.time()
        dt = now - prev_time
        prev_time = now
        fps = fps * 0.8 + (1.0 / dt) * 0.2 if dt > 0 else fps

        # Heads-up display (HUD)
        status = []
        status.append(f"FPS: {fps:4.1f}")
        status.append(f"Hands: {len(hands_info)}")
        status.append(f"Blocks: {len(blocks)}")
        status.append(f"Grabs: {sum(1 for b in blocks if b['held_by'] is not None)}")
        y0 = 28
        for i, s in enumerate(status):
            cv2.putText(frame, s, (12, y0 + i * 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 3, cv2.LINE_AA)
            cv2.putText(frame, s, (12, y0 + i * 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 1, cv2.LINE_AA)

        # Helper instructions at the bottom
        hint = "Pinch to grab/move | N add | G grid | M x10 | C clear | R reset | Q quit"
        cv2.putText(frame, hint, (12, h - 16), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 3, cv2.LINE_AA)
        cv2.putText(frame, hint, (12, h - 16), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 1, cv2.LINE_AA)

        cv2.imshow("Hand Block Picker", frame)
        key = cv2.waitKey(1) & 0xFF  # keyboard controls
        if key == ord('q'):
            break
        if key == ord('r'):
            # Reset starter blocks
            cols = 3
            gap = block_size + 20
            cx = w // 2 - gap
            cy = h // 2
            blocks = [
                {"center": [cx + i * gap, cy], "size": block_size, "color": palette[i % len(palette)], "held_by": None}
                for i in range(cols)
            ]
            grabbing_states = []
        if key == ord('n'):
            # Add a new block at the first hand's pointer (or center if no hand)
            if result.multi_hand_landmarks and len(hands_info) > 0:
                px, py = hands_info[0]["pointer"]
            else:
                px, py = w // 2, h // 2
            blocks.append({"center": [int(px), int(py)], "size": block_size, "color": palette[len(blocks) % len(palette)], "held_by": None})
        if key == ord('g'):
            # Add a centered grid of blocks (does not clear existing)
            rows, cols = 3, 4
            gap = block_size + 20
            start_x = w // 2 - (cols - 1) * gap // 2
            start_y = h // 2 - (rows - 1) * gap // 2
            for r in range(rows):
                for c in range(cols):
                    cx = start_x + c * gap
                    cy = start_y + r * gap
                    blocks.append({"center": [cx, cy], "size": block_size, "color": palette[len(blocks) % len(palette)], "held_by": None})
        if key == ord('m'):
            # Add 10 random blocks within margins
            margin = block_size // 2 + 5
            for _ in range(10):# 10 blocks at random locations (you can add in the future)
                rx = int(np.random.randint(margin, max(margin + 1, w - margin)))
                ry = int(np.random.randint(margin, max(margin + 1, h - margin)))
                blocks.append({"center": [rx, ry], "size": block_size, "color": palette[len(blocks) % len(palette)], "held_by": None})
        if key == ord('c'):
            # Clear all blocks
            blocks = []

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
