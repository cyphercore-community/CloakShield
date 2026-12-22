def scan_and_clean_image(image_bytes: bytes, remove_metadata: bool = True, blur_sensitive: bool = True):
    # TODO (Fatima): Replace with EXIF removal + EasyOCR + OpenCV/YOLO blur
    report = {
        "gps_found": False,
        "metadata_removed": remove_metadata,
        "detected_text": [],
        "blurred_objects": [],
        "status": "stub_mode"
    }
    return image_bytes, report