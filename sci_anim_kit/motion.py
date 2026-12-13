"""Easing helpers. All take progress p (any float) and clamp it to 0..1 first."""


def cl(p):
    return float(min(1.0, max(0.0, p)))


def ease(p):
    """smoothstep: 0 -> 1 with zero slope at both ends."""
    p = cl(p)
    return p * p * (3 - 2 * p)


def smoother(p):
    """smootherstep (6p^5 - 15p^4 + 10p^3): also zero curvature at the ends, good for camera moves."""
    p = cl(p)
    return p * p * p * (p * (6 * p - 15) + 10)


def out_cubic(p):
    return 1 - (1 - cl(p)) ** 3


def out_back(p, s=1.6):
    """Overshoots 1 slightly, then settles. s = overshoot strength."""
    p = cl(p) - 1
    return 1 + (s + 1) * p ** 3 + s * p ** 2


def win(t, a, b, fi=0.35, fo=0.35):
    """Visibility of an element shown from a to b seconds: fades in over fi s, out over fo s (fo=0: stays)."""
    return min(ease((t - a) / fi), 1 - ease((t - (b - fo)) / fo)) if fo else ease((t - a) / fi)
