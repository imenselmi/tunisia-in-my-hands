# Tunisia in My Hands 🇹🇳

A hand-controlled journey through Tunisia. Open a star portal with your hand and travel across all 24 governorates, from Sidi Bou Said in the morning, to El Jem at noon, the Sahara at sunset, and a jasmine night at the end. Every place has bilingual captions in English and Arabic.

Python, webcam, CPU only. No GPU needed.

# What is this?

Tunisia in My Hands is an interactive computer vision project. Your webcam watches your hands, and your hands control a small floating 3D world drawn on top of your own video. Make an "L" to open a star portal, close your other hand into a fist to explode into the next place, and move your hand to spin the world. Each stop is one of Tunisia's 24 governorates with a short English and Arabic caption, and the tour ends with a jasmine finale.

It is made for storytelling videos: press R to record the screen, or A for an automatic tour.

Everything runs on a normal laptop CPU. There is no game engine, no 3D library and no GPU. The 3D worlds are drawn by hand with a few lines of math.

## Run (Windows, Python 3.12)

Double-click `run.bat`, or:

```
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python main.py
```

The hand model downloads automatically on the first run.

## Gestures and keys

| Action | Result |
|---|---|
| L with one hand | open the star portal |
| Fist with the other hand | boom, next world (after night it closes) |
| Move the other hand left or right, not in a fist | spin the world |

| Key | Result |
|---|---|
| R | start / stop recording |
| Space or N | next place |
| B | previous place |
| C | restart |
| A | automatic tour, 8 seconds per place |
| T | show / hide captions |
| D | show / hide hand dots |
| Q | quit |

## The tour

24 governorates, north to south, each with one well-known place, then a jasmine finale. The list and texts are in `places.py` (English) and `arabic_text.py` (Arabic). Edit them freely.

## Resources

- [MediaPipe Hand Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker) - hand tracking
- [OpenCV Python](https://docs.opencv.org/4.x/d6/d00/tutorial_py_root.html) - camera and drawing
- [Pillow](https://pillow.readthedocs.io/) - text rendering
- [arabic-reshaper](https://github.com/mpcabd/python-arabic-reshaper) and [python-bidi](https://github.com/MeirKriheli/python-bidi) - correct Arabic letters and right-to-left order
- [NumPy](https://numpy.org/doc/)

## Support the project

If you enjoyed this project:

- ⭐ **Star this repo** on GitHub. It helps a lot and takes one second.
- 👤 **Follow me on GitHub** for more computer vision and creative coding projects.
- 💼 **Connect with me on LinkedIn:** [Imen Selmi](https://www.linkedin.com/in/imen-selmi/)
- 🍴 Fork it, add your own city or country, and share what you make.

Made with ❤️ in Tunisia by Imen Selmi.
