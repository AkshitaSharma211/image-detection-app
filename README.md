# Image Processing & Object Detection App

A Python application for uploading images, detecting objects with a pre-trained YOLO model, applying basic image processing, and keeping a history of results. Built for the WebSeeder Technologies Python Developer Intern assessment.

**Author:** Akshita Sharma
**Live demo:** https://image-detection-app.streamlit.app/

## Screenshots

### Upload
Multi-image upload from the sidebar, with a preview grid.

![Upload](docs/screenshots/upload.png)

### Detect
Bounding boxes with class name and confidence, total count, per-category counts, an adjustable confidence slider, and per-image inference time.

![Detect](docs/screenshots/detect.png)

### Performance statistics
Images processed, average inference time, a per-image table, and a one-click ZIP of all results.

![Statistics](docs/screenshots/stats.png)

### Process
Edit controls: grayscale, brightness and contrast, resize, rotate, blur, edge detection and reset.

![Process controls](docs/screenshots/process_controls.png)

Original and processed images shown side by side.

![Process result](docs/screenshots/process_result.png)

### History
Saved results that survive an app restart. Records can be opened and deleted.

![History](docs/screenshots/history.png)

## Features

### Core (all completed)
- **Upload:** single or multiple JPG, JPEG and PNG images with previews. Files are validated by their real content, not just the extension. Duplicate file names are renamed automatically.
- **Object detection:** bounding boxes, class name and confidence score, total object count, category-wise counts, and an adjustable minimum confidence threshold.
- **Image processing:** grayscale, brightness and contrast, resize, rotate, blur, edge detection and reset to original. Operations can be chained.
- **Processing history:** stored in SQLite with image name, date, detected objects and object count. Records can be viewed and deleted, and they persist after restarting the app.
- **Export:** processed image, image with bounding boxes, and detection results as CSV or JSON.
- **Error handling:** invalid or corrupted images, unsupported formats, images with no detectable objects, missing input, model loading or processing failures, and unexpected errors.

### Bonus (completed)
- Original vs processed image comparison (Process page)
- Batch processing: multi-image upload and a single ZIP download of all results
- Performance statistics: inference time per image, average time, model and image size
- Automated tests: 19 pytest tests (validation, processing, export)
- REST API with FastAPI: `/health`, `/detect`, `/process`

### Not implemented
- Real-time webcam detection
- Object detection in uploaded videos

## Installation

Requires Python 3.10 or newer.

```bash
git clone https://github.com/AkshitaSharma211/image-detection-app.git
cd image-detection-app
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

The YOLO model weights download automatically on the first run, so an internet connection is needed once.

## Running

**Web app**

```bash
streamlit run app.py
```

Open http://localhost:8501. Use the sidebar to upload images and move between Upload, Detect, Process and History.

**REST API (optional)**

```bash
uvicorn api:app --port 8000
```

Open http://localhost:8000/docs to try the endpoints:

| Endpoint | Purpose |
|---|---|
| `GET /health` | Server status |
| `POST /detect` | Upload an image and a confidence value; returns JSON with total, category counts and detections |
| `POST /process` | Upload an image and an operation (`grayscale`, `edges`, `blur`, `rotate`, `resize`, `brightness`); returns a PNG |

The API and the web app run independently. Both reuse the logic in `src/`.

**Tests**

```bash
python -m pytest -v
```

## Trying the error handling

`sample_images/fake_corrupted.png` is a text file with a `.png` name. Uploading it shows a clear warning, and any valid images uploaded with it still work.

## Project structure

```
image-detection-app/
├── app.py                  # Streamlit entry point
├── api.py                  # FastAPI REST endpoints
├── requirements.txt
├── README.md
├── src/                    # Core logic (no Streamlit code)
│   ├── config.py
│   ├── errors.py
│   ├── validation.py
│   ├── detector.py
│   ├── processing.py
│   ├── history.py
│   └── export.py
├── ui/                     # Streamlit screens
│   ├── upload_view.py
│   ├── detection_view.py
│   ├── processing_view.py
│   └── history_view.py
├── tests/                  # pytest unit tests
├── sample_images/          # Images for trying the app
├── docs/screenshots/       # README screenshots
└── .streamlit/config.toml  # Theme settings
```

| Folder | Role |
|---|---|
| `src/` | All logic: validation, detection, processing, history, export |
| `ui/` | Screens only; they call `src/` |
| `app.py`, `api.py` | Two front ends that share `src/` |

`data/` (database and saved images) is created at runtime and is gitignored.

## Technical approach

- **Detection:** the model runs once per image at a low confidence (0.05). The slider only filters that stored list, so changing the threshold is instant and needs no re-inference. Results are cached per image.
- **Validation:** checks extension, empty file, size, real image format via Pillow, and a full decode to catch truncated files. EXIF rotation is applied so phone photos are upright.
- **Processing:** pure functions that return new images, so reset always restores the original.
- **History:** images are saved as files, and the database stores the path and detections as JSON. SQL uses parameterised queries.
- **Error handling:** expected problems raise custom `AppError` subclasses with user-friendly messages. Unexpected errors are logged with a traceback and shown as a generic message. A failure on one image does not stop the others.
- **Structure:** `src/` has no UI code, so the Streamlit app and the FastAPI service share the same logic.

## Libraries and models

- **Streamlit:** web interface
- **Ultralytics YOLOv8** (`yolov8n.pt`, pre-trained on COCO, 80 classes). No training was done.
- **PyTorch:** model runtime
- **OpenCV:** drawing and image operations
- **NumPy, Pillow:** image handling
- **pandas:** tables
- **SQLite** (Python standard library): history storage
- **FastAPI, Uvicorn, python-multipart:** REST API
- **pytest:** tests

## Credits and licences

- The YOLOv8 model and the `ultralytics` library are by Ultralytics, licensed under AGPL-3.0. They are used as an unmodified dependency.
- No existing application repository was copied. The application code was written by me with AI assistance, and I can explain and modify every part of it.
- `bus.jpg` and `zidane.jpg` in `sample_images/` come from the Ultralytics examples. The other sample images come from the COCO dataset, whose images carry Creative Commons licences.

## Known limitations

- The model recognises only the 80 COCO categories. Uncommon, small or unusual objects can be missed or mislabelled, and bright screens are sometimes detected as TVs.
- Very low thresholds (about 0.05 to 0.2) show many false positives. The default is 0.50.
- Detection runs on the original uploaded image, not on processed versions.
- The model downscales images internally (to 640 px), so very small objects in large photos may be missed.
- Uploads over 10 MB are rejected.
- The API has had only light testing and no authentication.
- History stores the annotated image at the threshold in use when it was saved.
- On the hosted version, history is not permanent: the server's disk resets when the app restarts or sleeps.
- Tested on macOS only.
