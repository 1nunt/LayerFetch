"""Palette extraction using dominant color clusters."""
def extract(image, cfg, cv=None, np=None):
    if cv is None:
        import cv2 as cv
    if np is None:
        import numpy as np
    pixels = cv.resize(image, (100, 100), interpolation=cv.INTER_AREA).reshape(-1, 3).astype(np.float32)
    _, labels, colors = cv.kmeans(pixels, 6, None, (cv.TERM_CRITERIA_EPS + cv.TERM_CRITERIA_MAX_ITER, 15, 1.0), 3, cv.KMEANS_PP_CENTERS)
    counts = np.bincount(labels.ravel(), minlength=6)
    best = max(range(6), key=lambda i: (float(np.ptp(colors[i])) + 2) * (int(counts[i]) + 1) ** .22)
    rgb = colors[best][::-1]
    brightness = int(cfg["accent_brightness"])
    rgb = rgb / max(1.0, float(rgb.max())) * brightness
    rgb = np.clip(brightness - (brightness - rgb) * 2.6, 95, 240)
    accent = rgb * .78 + 55
    body = rgb * .3 + 177
    background = accent * .09
    def hexa(array):
        return "#" + "".join(f"{int(max(0,min(255,v))):02x}" for v in array)
    return hexa(accent), hexa(body), hexa(background)
