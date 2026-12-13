"""Typewriter captions in English and Arabic, in a panel under the model."""
import os
import arabic_reshaper
import numpy as np
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont

FONTS = ["C:/Windows/Fonts/tahomabd.ttf", "C:/Windows/Fonts/arialbd.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
FONT = next((f for f in FONTS if os.path.exists(f)), None)
if FONT is None:
    raise SystemExit("No Arabic font found. Add a .ttf path to FONTS in typing_text.py")

def font(size):
    return ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.BASIC)

BIG, SMALL = font(30), font(20)
SPEED = 9                        # average letters per second (slow, like a keyboard)
PW, PH = 760, 150                # panel size

def typed(text, seconds):
    """How many letters are visible after `seconds`: uneven rhythm, longer pauses at spaces."""
    if seconds <= 0:
        return 0
    t = 0.0
    for i, ch in enumerate(text):
        t += (1 / SPEED) * (0.55 + 0.9 * ((i * 7919 + 13) % 10) / 10)   # steady uneven rhythm
        if ch == " ":
            t += 0.10
        if t > seconds:
            return i
    return len(text)

def duration(text):
    n = len(text)
    return next((s / 100 for s in range(0, 100000) if typed(text, s / 100) >= n), n / SPEED)

def arabic(text):
    """Join the letters and set right-to-left order."""
    return get_display(arabic_reshaper.reshape(text))

def draw_typing(img, cx, top, age, english, arab):
    """english and arab are (title, description). age = seconds since the scene began."""
    if age < 0.5:                                # short wait for the boom
        return
    n1, n2, a1, a2 = len(english[0]), len(english[1]), len(arab[0]), len(arab[1])   # show all text at once
    H, W = img.shape[:2]
    x = int(min(max(cx - PW // 2, 10), W - PW - 10))
    y = int(min(max(top, 10), H - PH - 60))   # stay well inside the visible frame
    roi = img[y:y + PH, x:x + PW]
    panel = Image.fromarray((roi * 0.45).astype(np.uint8)[:, :, ::-1].copy())
    d = ImageDraw.Draw(panel)
    cursor, typing_title = "", False
    lines = [(english[0][:n1] + (cursor if typing_title else ""), BIG, (255, 205, 60), 8),
             (arabic(arab[0][:a1]), BIG, (255, 205, 60), 44),
             (english[1][:n2] + (cursor if not typing_title and n2 < len(english[1]) else ""), SMALL, (255, 255, 255), 90),
             (arabic(arab[1][:a2]), SMALL, (255, 255, 255), 122)]
    for text, f, colour, ly in lines:
        d.text(((PW - d.textlength(text, font=f)) / 2, ly), text, font=f, fill=colour)
    roi[:] = np.array(panel)[:, :, ::-1]
