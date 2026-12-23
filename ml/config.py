from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ML_DIR = Path(__file__).resolve().parent
DATA_DIR = Path(r"C:\project\drowsy-driver\ml\data.py\eyes")
CACHE_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"

IMG_SIZE = 64
MAX_PER_CLASS = 5000
TRAIN_FRAC = 0.70
VAL_FRAC = 0.15
SEED = 42

FILTERS = (16, 32, 64)
DENSE_UNITS = 64
DROPOUT = 0.3
LEARNING_RATE = 1e-3
BATCH_SIZE = 64
MAX_EPOCHS = 30