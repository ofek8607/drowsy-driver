import numpy as np
from PIL import Image

try:
    from ml.config import IMG_SIZE
except ImportError:
    from config import IMG_SIZE


def to_model_input(img: Image.Image) -> np.ndarray:
    gray = img.convert("L").resize((IMG_SIZE, IMG_SIZE), Image.BILINEAR)
    return np.asarray(gray, dtype=np.uint8)[..., np.newaxis]