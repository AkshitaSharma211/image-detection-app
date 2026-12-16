"""Central configuration. Change values here, nowhere else."""
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
IMAGES_DIR = DATA_DIR / "images"
DB_PATH = DATA_DIR / "history.db"

# Upload validation
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}
MAX_FILE_SIZE_MB = 10
ALLOWED_FORMATS = {"JPEG", "PNG"}   # what Pillow reports after reading the file's real contents

# Detection
MODEL_NAME = "yolov8n.pt"
BASE_CONFIDENCE = 0.05      # model runs at this low value; UI filters upward
DEFAULT_CONFIDENCE = 0.50   # slider starting value
CONFIDENCE_MIN, CONFIDENCE_MAX, CONFIDENCE_STEP = 0.05, 0.95, 0.05

# Processing defaults and limits
BRIGHTNESS_RANGE = (-100, 100)
CONTRAST_RANGE = (0.5, 3.0)
RESIZE_PERCENT_RANGE = (10, 200)
BLUR_KERNEL_RANGE = (1, 31)   # must be odd, enforced in processing.py
CANNY_THRESHOLDS = (100, 200)


def ensure_dirs() -> None:
    """Create runtime folders (data/ is gitignored, so it won't exist on a fresh clone)."""
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)