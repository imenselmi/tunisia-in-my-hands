"""Turns 21 hand points into a gesture name."""
import math

def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])

def gesture(p):
    """p = 21 (x, y) pixel points. Returns 'L', 'fist' or 'other'."""
    wrist = p[0]
    # A finger is "up" when its tip is clearly farther from the wrist than its middle joint.
    up = [dist(p[tip], wrist) > dist(p[tip - 2], wrist) * 1.15 for tip in (8, 12, 16, 20)]
    thumb_out = dist(p[4], p[5]) > 0.65 * dist(wrist, p[5])
    if up[0] and thumb_out and not any(up[1:]):
        return "L"
    if not any(up):
        return "fist"
    return "other"
