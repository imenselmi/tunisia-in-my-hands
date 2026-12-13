"""One Day in Tunisia: L = open the portal, fist (other hand) = next scene.
Keys: R record, SPACE next scene, C restart, D hand dots, T captions, Q quit."""
import math, os, sys, time, urllib.request
import numpy as np
import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from gestures import gesture, dist
from scene import draw_world, Particles, WORLDS
from places import PLACES
from arabic_text import ARABIC
from typing_text import draw_typing

CAMERA = 0                  # try 1 if the wrong camera opens
W, H = 1280, 720
MODEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand_landmarker.task")
MODEL_URL = ("https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
             "hand_landmarker/float16/1/hand_landmarker.task")
BONES = [(0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(6,7),(7,8),(5,9),(9,10),(10,11),(11,12),
         (9,13),(13,14),(14,15),(15,16),(13,17),(17,18),(18,19),(19,20),(0,17)]
WORLDS.update({i: p[3] for i, p in enumerate(PLACES, 1)})
LIGHT = [(215, 185, 235), (120, 200, 250), (70, 120, 240), (120, 50, 30)]
TINTS = {i: LIGHT[(i - 1) % 4] for i in range(1, len(PLACES) + 1)}

def write(img, text, y, scale, colour=(255, 255, 255)):
    font = cv2.FONT_HERSHEY_DUPLEX
    x = (W - cv2.getTextSize(text, font, scale, 2)[0][0]) // 2
    cv2.putText(img, text, (x, y), font, scale, (0, 0, 0), 5, cv2.LINE_AA)
    cv2.putText(img, text, (x, y), font, scale, colour, 2, cv2.LINE_AA)

class Story:
    def __init__(self):
        self.scene, self.pos, self.size, self.wrist = 0, (900, 340), 150, None
        self.l_frames, self.fist_frames, self.armed, self.changed = 0, 0, True, 0
        self.text, self.angle = True, 0.0
        self.particles = Particles()

    def next_scene(self, step=1):
        self.scene = (self.scene + step) % (len(PLACES) + 1)
        self.changed = time.time()
        if self.scene != 1:
            self.particles.burst(*self.pos, self.scene)

    def update(self, hands):
        if self.scene == 0:                        # waiting for the "L"
            ls = [h for h in hands if gesture(h) == "L"]
            self.l_frames = self.l_frames + 1 if ls else 0
            if self.l_frames >= 6 and time.time() - self.changed > 2:
                self.wrist = ls[0][0]
                self.next_scene()
            return
        holder = min(hands, key=lambda h: dist(h[0], self.wrist), default=None)
        if holder and dist(holder[0], self.wrist) < 300:
            self.wrist = holder[0]
            target = min(max(dist(holder[0], holder[9]) * 1.3, 120), 190)
            self.size += (target - self.size) * 0.1
            tx = (holder[4][0] + holder[8][0]) / 2
            ty = holder[4][1] - self.size * 0.8    # island rests above the thumb
            self.pos = (self.pos[0] + (tx - self.pos[0]) * 0.3,
                        self.pos[1] + (ty - self.pos[1]) * 0.3)
        else:
            holder = None
        for h in hands:                            # free hand spins the world
            if h is not holder and gesture(h) == "other":
                self.angle = (h[0][0] / W) * 9
        fist = any(h is not holder and gesture(h) == "fist" for h in hands)
        self.fist_frames = self.fist_frames + 1 if fist else 0
        self.armed = self.armed or not fist
        if self.fist_frames >= 6 and self.armed and time.time() - self.changed > 1.5:
            self.next_scene()
            self.armed = False

    def draw(self, img):
        age, t = time.time() - self.changed, time.time()
        if self.scene:
            tint = np.full_like(img, TINTS[self.scene])      # time-of-day light
            cv2.addWeighted(img, 0.8, tint, 0.2, 0, dst=img)
            x = int(self.pos[0])
            y = int(min(self.pos[1], 500 - self.size * 1.7))         # keep the design high so the text fits under it
            self.design = (x, y)
            r = self.size * (min(age / 0.6, 1) if self.scene == 1 else 1)
            draw_world(img, self.scene, x, y, r, self.angle + t * 0.35, t, age)
            for turn in (0, math.pi / 4):                    # rotating 8-point star portal
                pts = [(int(x + r * 1.6 * math.cos(turn + t * 0.2 + i * math.pi / 2)),
                        int(y + r * 1.6 * math.sin(turn + t * 0.2 + i * math.pi / 2)))
                       for i in range(4)]
                cv2.polylines(img, [np.array(pts)], True, (60, 200, 250), 2, cv2.LINE_AA)
                for p in pts:
                    cv2.circle(img, p, 6, (255, 255, 255), -1, cv2.LINE_AA)
        self.particles.draw(img)
        if self.text and self.scene:
            city, place, about, _ = PLACES[self.scene - 1]
            ar_city, ar_place, ar_about = ARABIC[self.scene - 1]
            x, y = self.design                       # the panel follows the model
            number = f"{self.scene}/24  " if self.scene <= 24 else ""
            draw_typing(img, x, y + self.size * 1.7 + 12, time.time() - self.changed,
                        (f"{number}{city} - {place}", about),
                        (f"{ar_city} - {ar_place}", ar_about))

def crop_16_9(frame):
    h, w = frame.shape[:2]
    if w * 9 > h * 16:
        cut = (w - h * 16 // 9) // 2
        frame = frame[:, cut:w - cut]
    else:
        cut = (h - w * 9 // 16) // 2
        frame = frame[cut:h - cut]
    return cv2.resize(frame, (W, H))

def main():
    if not os.path.exists(MODEL):
        print("Downloading the hand model (first run only)...")
        urllib.request.urlretrieve(MODEL_URL, MODEL + ".part")
        os.replace(MODEL + ".part", MODEL)
    with open(MODEL, "rb") as f:
        model_bytes = f.read()
    detector = vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
        base_options=python.BaseOptions(model_asset_buffer=model_bytes),
        running_mode=vision.RunningMode.VIDEO, num_hands=2))

    cam = cv2.VideoCapture(CAMERA, cv2.CAP_DSHOW if sys.platform == "win32" else cv2.CAP_ANY)
    cam.set(cv2.CAP_PROP_FRAME_WIDTH, W)
    cam.set(cv2.CAP_PROP_FRAME_HEIGHT, H)
    if not cam.isOpened():
        sys.exit("Camera not found. Close Zoom/Teams or change CAMERA in main.py.")

    story, writer, dots, auto = Story(), None, True, False
    written, rec_start, last_ms = 0, 0, 0
    while True:
        ok, frame = cam.read()
        if not ok:
            break
        frame = cv2.flip(crop_16_9(frame), 1)     # mirror, like a selfie
        rgb = cv2.cvtColor(cv2.resize(frame, (640, 360)), cv2.COLOR_BGR2RGB)
        last_ms = max(last_ms + 1, int(time.monotonic() * 1000))
        result = detector.detect_for_video(
            mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), last_ms)
        hands = [[(p.x * W, p.y * H) for p in hand] for hand in result.hand_landmarks]

        story.update(hands)
        if auto and story.scene and time.time() - story.changed > 8:
            story.next_scene()
        story.draw(frame)
        if dots:
            for hand in hands:
                q = [(int(x), int(y)) for x, y in hand]
                for a, b in BONES:
                    cv2.line(frame, q[a], q[b], (200, 200, 255), 1, cv2.LINE_AA)
                for p in q:
                    cv2.circle(frame, p, 5, (60, 40, 255), -1, cv2.LINE_AA)

        view = frame.copy()
        if writer:                                # keep video at real speed
            due = int((time.time() - rec_start) * 30)
            while written < due:
                writer.write(frame)
                written += 1
            cv2.circle(view, (30, 30), 10, (0, 0, 255), -1)   # not saved in video
        cv2.imshow("One Day in Tunisia", view)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q") or key == 27:
            break
        elif key == ord("r"):
            if writer:
                writer.release()
                writer = None
            else:
                name = time.strftime("recording_%Y%m%d_%H%M%S.mp4")
                writer = cv2.VideoWriter(name, cv2.VideoWriter_fourcc(*"mp4v"), 30, (W, H))
                written, rec_start = 0, time.time()
        elif key == ord(" "):
            story.next_scene()
        elif key == ord("c"):
            story = Story()
        elif key == ord("n"):
            story.next_scene()
        elif key == ord("b"):
            story.next_scene(-1)
        elif key == ord("a"):
            auto = not auto
            if auto and not story.scene:
                story.next_scene()
        elif key == ord("t"):
            story.text = not story.text
        elif key == ord("d"):
            dots = not dots

    if writer:
        writer.release()
    cam.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
