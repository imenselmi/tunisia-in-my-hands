# One Day in Tunisia

A hand-controlled journey: morning in Sidi Bou Said, noon at El Jem, sunset in the Sahara, night with jasmine. Python, webcam, CPU only.

## Run (Windows, Python 3.12)
Double-click `run.bat`, or:

    py -3.12 -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python main.py

## Gestures and keys
| Action | Result |
|---|---|
| L with one hand | open the star portal |
| Fist with the other hand | boom, next world (after night it closes) |
| Move the other hand left or right, not in a fist | spin the world |
| R / Space / C | record / next / restart |
| T / D / Q | captions / hand dots / quit |

| N / B | next / previous place |
| A | automatic tour, 8 seconds per place |

## The tour
24 governorates, north to south, each with one well-known place, then a jasmine finale. The list and texts are in `places.py`; edit them freely.
