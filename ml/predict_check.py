import sys
from pathlib import Path
from PIL import Image
import keras

try:
    from ml import config
    from ml.preprocess import to_model_input
except ImportError:
    import config
    from preprocess import to_model_input


def main():
    if len(sys.argv) < 2:
        print("Usage: python ml/predict_check.py <image_path>")
        return

    model = keras.models.load_model(config.MODELS_DIR / "eye_cnn.keras")
    p = Path(sys.argv[1])
    with Image.open(p) as im:
        x = to_model_input(im)[None, ...]

    prob = float(model.predict(x, verbose=0)[0][0])
    pred = int(prob >= 0.5)
    print(pred)


if __name__ == "__main__":
    main()