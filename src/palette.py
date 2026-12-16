"""Build a readable terminal theme from the wallpaper's strongest hue."""
import colorsys


def theme_from_rgb(rgb, brightness):
    red, green, blue = (float(channel) / 255 for channel in rgb)
    hue, saturation, _ = colorsys.rgb_to_hsv(red, green, blue)
    chroma = max(red, green, blue) - min(red, green, blue)
    # Fade the boost near grayscale so compression noise stays neutral.
    strength = min(1.0, max(0.0, (chroma * 255 - 3) / 17))
    vivid = min(0.86, (saturation * 1.6 + 0.68) * strength)
    peak = min(1.0, max(0.0, float(brightness) / 240))

    def color(s, v):
        values = colorsys.hsv_to_rgb(hue, s, v)
        return "#" + "".join(f"{round(channel * 255):02x}" for channel in values)

    # Lift deep blues and violets enough to read on a dark background.
    r, g, b = colorsys.hsv_to_rgb(hue, vivid, peak)
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    if luma < 0.56 * peak and luma < peak:
        vivid *= 0.44 * peak / (peak - luma)
    return color(vivid, peak), color(vivid * 0.43, 1), color(vivid * 0.84, 0.135)


def extract(image, cfg, cv=None, np=None):
    if cv is None:
        import cv2 as cv
    if np is None:
        import numpy as np
    pixels = cv.resize(image, (100, 100), interpolation=cv.INTER_AREA).reshape(-1, 3).astype(np.float32)
    _, labels, colors = cv.kmeans(pixels, 6, None, (cv.TERM_CRITERIA_EPS + cv.TERM_CRITERIA_MAX_ITER, 15, 1.0), 3, cv.KMEANS_PP_CENTERS)
    counts = np.bincount(labels.ravel(), minlength=6)
    best = max(range(6), key=lambda i: float(np.ptp(colors[i])) * (int(counts[i]) + 1) ** .18)
    return theme_from_rgb(colors[best][::-1], cfg["accent_brightness"])
