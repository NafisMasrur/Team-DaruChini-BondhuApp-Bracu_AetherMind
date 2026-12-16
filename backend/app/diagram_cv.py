"""Classical Computer Vision (OpenCV) Diagram Analyzer (Zero LLM).

Detects geometric figures (right triangles, triangles, rectangles/squares,
circles) from textbook/hand-drawn diagrams, extracts numeric/unit labels via
local OCR (or optional hint text), synthesizes a structured Bondhu problem
statement, and runs Bondhu's deterministic math/physics solvers.
"""
from __future__ import annotations

import math
import re
from typing import Any

from . import ocr, solvers


def _angle_deg(p0, p1, p2) -> float:
    v1 = (float(p0[0] - p1[0]), float(p0[1] - p1[1]))
    v2 = (float(p2[0] - p1[0]), float(p2[1] - p1[1]))
    n1 = math.hypot(*v1)
    n2 = math.hypot(*v2)
    if n1 < 1e-6 or n2 < 1e-6:
        return 0.0
    cos_a = max(-1.0, min(1.0, (v1[0] * v2[0] + v1[1] * v2[1]) / (n1 * n2)))
    return math.degrees(math.acos(cos_a))


def detect_shapes(image_bytes: bytes) -> list[dict[str, Any]]:
    """Detect primary geometric shapes in an image using OpenCV contour analysis."""
    import cv2
    import numpy as np

    arr = np.frombuffer(image_bytes, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_GRAYSCALE)
    if img is None or img.size == 0:
        return []

    h, w = img.shape
    min_area = max(400.0, (h * w) * 0.01)
    max_area = (h * w) * 0.92

    blurred = cv2.GaussianBlur(img, (5, 5), 0)
    # Use adaptive + Otsu binary to catch dark lines on light background
    _, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    contours, _ = cv2.findContours(thresh, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)

    shapes: list[dict[str, Any]] = []
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area < min_area or area > max_area:
            continue
        peri = cv2.arcLength(cnt, True)
        if peri <= 0:
            continue
        approx = cv2.approxPolyDP(cnt, 0.03 * peri, True)
        x, y, bw, bh = cv2.boundingRect(approx)
        verts = len(approx)

        if verts == 3:
            pts = [p[0] for p in approx]
            angles = [
                _angle_deg(pts[2], pts[0], pts[1]),
                _angle_deg(pts[0], pts[1], pts[2]),
                _angle_deg(pts[1], pts[2], pts[0]),
            ]
            is_right = any(abs(a - 90.0) <= 10.0 for a in angles)
            shapes.append(
                {
                    "type": "right_triangle" if is_right else "triangle",
                    "vertices": 3,
                    "angles_deg": [round(a, 1) for a in angles],
                    "bbox": [int(x), int(y), int(bw), int(bh)],
                    "area_px": round(float(area), 1),
                }
            )
        elif verts == 4:
            aspect = bw / float(max(1, bh))
            kind = "square" if 0.85 <= aspect <= 1.15 else "rectangle"
            shapes.append(
                {
                    "type": kind,
                    "vertices": 4,
                    "aspect_ratio": round(aspect, 2),
                    "bbox": [int(x), int(y), int(bw), int(bh)],
                    "area_px": round(float(area), 1),
                }
            )
        elif verts >= 7:
            circularity = (4.0 * math.pi * area) / (peri * peri)
            if circularity >= 0.72:
                shapes.append(
                    {
                        "type": "circle",
                        "vertices": int(verts),
                        "circularity": round(circularity, 2),
                        "radius_px": round((bw + bh) / 4.0, 1),
                        "bbox": [int(x), int(y), int(bw), int(bh)],
                        "area_px": round(float(area), 1),
                    }
                )

    # Deduplicate overlapping contours of the same shape type and sort largest first
    shapes.sort(key=lambda s: -s["area_px"])
    deduped: list[dict[str, Any]] = []
    for s in shapes:
        bx, by, bw, bh = s["bbox"]
        duplicate = False
        for d in deduped:
            dx, dy, dw, dh = d["bbox"]
            if abs(bx - dx) < 20 and abs(by - dy) < 20 and abs(bw - dw) < 30 and abs(bh - dh) < 30:
                duplicate = True
                break
        if not duplicate:
            deduped.append(s)
    return deduped[:5]


def _extract_numbers(text: str) -> list[str]:
    norm = (text or "").translate(str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789"))
    return re.findall(r"\d+(?:\.\d+)?", norm)


def _synthesize_problem(primary_shape: str | None, nums: list[str], raw_text: str) -> str:
    if primary_shape == "right_triangle" and len(nums) >= 2:
        return f"একটি সমকোণী ত্রিভুজের দুটি বাহু {nums[0]} এবং {nums[1]} হলে অতিভুজ কত?"
    if primary_shape == "circle" and len(nums) >= 1:
        return f"একটি বৃত্তের ব্যাসার্ধ {nums[0]} হলে ক্ষেত্রফল কত?"
    if primary_shape in ("rectangle", "square") and len(nums) >= 2:
        return f"একটি আয়তক্ষেত্রের দৈর্ঘ্য {nums[0]} এবং প্রস্থ {nums[1]} হলে ক্ষেত্রফল কত?"
    if primary_shape == "square" and len(nums) >= 1:
        return f"একটি বর্গক্ষেত্রের বাহু {nums[0]} হলে ক্ষেত্রফল কত?"
    return raw_text.strip()


def analyze_diagram(image_bytes: bytes, hint_text: str = "", mime: str = "image/png") -> dict[str, Any]:
    """Analyze a geometric diagram image using OpenCV + local OCR + Bondhu deterministic solvers."""
    shapes = detect_shapes(image_bytes)
    primary = shapes[0]["type"] if shapes else None

    ocr_text = ""
    if not hint_text.strip():
        try:
            ocr_text = ocr.read(image_bytes, mime) or ""
        except Exception:
            ocr_text = ""

    combined_text = (hint_text.strip() or ocr_text.strip())
    nums = _extract_numbers(combined_text)
    synthesized = _synthesize_problem(primary, nums, combined_text)

    solve_result = None
    if synthesized:
        try:
            raw_res = solvers.solve(synthesized)
            if raw_res is not None:
                solve_result = {"type_id": raw_res.type_id, **raw_res.to_dict("bn")}
        except Exception:
            solve_result = None

    return {
        "detected_shapes": shapes,
        "primary_shape": primary,
        "extracted_text": combined_text,
        "extracted_numbers": nums,
        "synthesized_problem": synthesized,
        "solved": bool(solve_result),
        "solve_result": solve_result,
    }
