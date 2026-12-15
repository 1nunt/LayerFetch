"""Human YuNet, anime LBP cascade, high-resolution crop or random detail."""
import random
from pathlib import Path

def crop(image, models, cfg, cv=None, np=None):
    if cv is None:
        import cv2 as cv
    if np is None:
        import numpy as np
    height, width = image.shape[:2]
    scale = min(1.0, float(cfg["detector_max_side"]) / max(width, height))
    smaller = cv.resize(image, (max(1, round(width * scale)),
                                max(1, round(height * scale))),
                        interpolation=cv.INTER_AREA if scale < 1 else cv.INTER_LINEAR)
    face = None
    yunet = Path(models) / "face.onnx"
    if yunet.is_file():
        detector = cv.FaceDetectorYN.create(str(yunet), "",
                    (smaller.shape[1], smaller.shape[0]),
                    float(cfg["face_threshold"]))
        result = detector.detect(smaller)[1]
        if result is not None and len(result):
            x, y, fw, fh = max(result, key=lambda f: float(f[2] * f[3] * f[-1]))[:4]
            face = (x / scale, y / scale, fw / scale, fh / scale)
    anime = Path(models) / "anime.xml"
    if face is None and anime.is_file():
        detector = cv.CascadeClassifier(str(anime))
        if detector.empty():
            raise RuntimeError("Anime cascade is invalid")
        gray = cv.equalizeHist(cv.cvtColor(smaller, cv.COLOR_BGR2GRAY))
        boxes = detector.detectMultiScale(gray, 1.08, 5, minSize=(36, 36))
        if len(boxes):
            x, y, fw, fh = max(boxes, key=lambda f: f[2] * f[3])
            face = (x / scale, y / scale, fw / scale, fh / scale)
    if face is not None:
        x, y, fw, fh = face
        size = max(1, min(round(max(fw, fh) * cfg["face_padding"]), width, height))
        top = max(0, min(height - size, round(y + fh * .46 - size / 2)))
        left = max(0, min(width - size, round(x + fw * .5 - size / 2)))
        return image[top:top + size, left:left + size], "face"
    size = max(1, min(width, height, round(min(width, height) * .34)))
    patches = []
    for _ in range(cfg["random_patches"]):
        top = random.randrange(height - size + 1)
        left = random.randrange(width - size + 1)
        patch = image[top:top + size, left:left + size]
        quality = float(cv.resize(patch, (64, 64), interpolation=cv.INTER_AREA).std())
        patches.append((quality, patch))
    return max(patches, key=lambda x: x[0])[1], "detail"

def portrait(image, output_size, cv=None):
    if cv is None:
        import cv2 as cv
    interpolation = cv.INTER_AREA if min(image.shape[:2]) > output_size else cv.INTER_CUBIC
    return cv.resize(image, (output_size, output_size), interpolation=interpolation)
