"""REST API for detection and processing. Run with:  uvicorn api:app --reload"""
from collections import Counter

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import Response

from src import config, export, processing
from src.detector import detect, filter_by_confidence
from src.errors import AppError, InvalidImageError, UnsupportedFormatError
from src.validation import validate_image

app = FastAPI(title="Image Detection API")

OPERATIONS = {
    "grayscale": lambda img, v: processing.to_grayscale(img),
    "edges": lambda img, v: processing.detect_edges(img),
    "blur": lambda img, v: processing.blur(img, v or 5),
    "rotate": lambda img, v: processing.rotate(img, v or 90),
    "resize": lambda img, v: processing.resize(img, v or 50),
    "brightness": lambda img, v: processing.adjust_brightness_contrast(img, v or 40, 1.0),
}


async def _read_image(file: UploadFile):
    try:
        return validate_image(file.filename or "", await file.read())
    except (UnsupportedFormatError, InvalidImageError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/detect")
async def detect_objects(
    file: UploadFile = File(...),
    confidence: float = Form(config.DEFAULT_CONFIDENCE),
):
    image = await _read_image(file)
    try:
        shown = filter_by_confidence(detect(image), confidence)
    except AppError as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    return {
        "image": file.filename,
        "threshold": confidence,
        "total_objects": len(shown),
        "category_counts": dict(Counter(d.label for d in shown).most_common()),
        "detections": [d.to_dict() for d in shown],
    }


@app.post("/process")
async def process_image(
    file: UploadFile = File(...),
    operation: str = Form(...),
    value: float = Form(0),
):
    if operation not in OPERATIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown operation. Choose from: {', '.join(OPERATIONS)}.",
        )
    image = await _read_image(file)
    result = OPERATIONS[operation](image, value)
    return Response(content=export.image_to_png_bytes(result), media_type="image/png")