import unittest

from src.palette import theme_from_rgb


def channels(color):
    return bytes.fromhex(color[1:])


def luminance(color):
    def linear(value):
        x = value / 255
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
    return sum(w * linear(c) for w, c in zip((0.2126, 0.7152, 0.0722), channels(color)))


class TestPalette(unittest.TestCase):
    def test_muted_warm_wallpaper(self):
        accent, text, background = theme_from_rgb((166, 155, 150), 240)
        for color in (accent, text, background):
            red, green, blue = channels(color)
            self.assertGreater(red, green)
            self.assertGreater(green, blue)
        self.assertGreater(max(channels(accent)) - min(channels(accent)), 150)

    def test_neutral_wallpapers(self):
        for rgb in ((0, 0, 0), (120, 120, 120), (255, 255, 255), (2, 3, 4)):
            for color in theme_from_rgb(rgb, 240):
                self.assertEqual(len(set(channels(color))), 1)

    def test_default_text_contrast(self):
        for rgb in ((255, 0, 0), (0, 0, 255), (0, 255, 0), (170, 40, 210), (0, 150, 150)):
            accent, text, background = theme_from_rgb(rgb, 240)
            for color in (accent, text):
                ratio = (luminance(color) + 0.05) / (luminance(background) + 0.05)
                self.assertGreaterEqual(ratio, 4.5)
