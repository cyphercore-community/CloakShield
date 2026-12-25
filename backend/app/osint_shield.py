import io
import re
import cv2
import numpy as np
import piexif
import easyocr
from PIL import Image
from ultralytics import YOLO

_reader = None
_yolo_model = None

def _get_reader():
    global _reader
    if _reader is None:
        _reader = easyocr.Reader(["en"], gpu=False)
    return _reader

def _get_yolo():
    global _yolo_model
    if _yolo_model is None:
        _yolo_model = YOLO("yolov8n.pt")
    return _yolo_model

def _luhn_ok(digits):
    total = 0
    for i, d in enumerate(reversed(digits)):
        n = int(d)
        if i % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0

PATTERNS = [
    ("EMAIL", re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")),
    ("CNIC", re.compile(r"\b\d{5}-\d{7}-\d\b")),
    ("PHONE", re.compile(r"\+\d{1,3}(?:[ -]?\d){7,12}\b|\b03\d{2}-?\d{7}\b")),
    ("CARD", re.compile(r"\b(?:\d[ -]?){12,18}\d\b")),
]

def _match_sensitive(text):
    hits = []
    for label, pattern in PATTERNS:
        for m in pattern.finditer(text):
            value = m.group()
            if label == "CARD":
                digits = re.sub(r"\D", "", value)
                if not _luhn_ok(digits):
                    continue
            hits.append({"type": label, "value": value})
    return hits

def scan_and_clean_image(image_bytes: bytes, remove_metadata: bool = True, blur_sensitive: bool = True):
    gps_found = False
    metadata_removed = False
    detected_text = []
    blurred_objects = []
    sensitive_boxes = []

    try:
        exif_dict = piexif.load(image_bytes)
        if exif_dict.get("GPS"):
            gps_found = True
    except Exception:
        pass

    np_arr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    if img is None:
        return image_bytes, {
            "gps_found": False,
            "metadata_removed": False,
            "detected_text": [],
            "blurred_objects": [],
            "status": "invalid_image",
        }

    h, w = img.shape[:2]

    try:
        reader = _get_reader()
        ocr_results = reader.readtext(image_bytes)
        for bbox, text, conf in ocr_results:
            hits = _match_sensitive(text)
            if hits:
                xs = [p[0] for p in bbox]
                ys = [p[1] for p in bbox]
                box = (int(min(xs)), int(min(ys)), int(max(xs)), int(max(ys)))
                detected_text.append({"text": text, "hits": hits})
                sensitive_boxes.append(box)
    except Exception:
        pass

    if blur_sensitive:
        try:
            model = _get_yolo()
            results = model(img, conf=0.4, verbose=False)
            TARGET_CLASSES = {"cell phone", "laptop", "book", "car", "truck", "bus", "motorcycle", "license plate"}
            for r in results:
                for box, cls in zip(r.boxes.xyxy, r.boxes.cls):
                    class_name = model.names[int(cls)]
                    if class_name in TARGET_CLASSES:
                        x1, y1, x2, y2 = map(int, box)
                        sensitive_boxes.append((x1, y1, x2, y2))
                        blurred_objects.append(class_name)
        except Exception:
            pass

    if blur_sensitive and sensitive_boxes:
        for (x1, y1, x2, y2) in sensitive_boxes:
            x1, y1 = max(0, x1), max(0, y1)
            x2, y2 = min(w, x2), min(h, y2)
            if x2 <= x1 or y2 <= y1:
                continue
            roi = img[y1:y2, x1:x2]
            img[y1:y2, x1:x2] = cv2.GaussianBlur(roi, (31, 31), 0)

    ok, encoded = cv2.imencode(".jpg", img)
    if not ok:
        return image_bytes, {
            "gps_found": gps_found,
            "metadata_removed": metadata_removed,
            "detected_text": detected_text,
            "blurred_objects": blurred_objects,
            "status": "encode_failed",
        }

    clean_bytes = encoded.tobytes()
    metadata_removed = bool(remove_metadata)

    report = {
        "gps_found": gps_found,
        "metadata_removed": metadata_removed,
        "detected_text": detected_text,
        "blurred_objects": blurred_objects,
        "status": "success",
    }
    return clean_bytes, report
