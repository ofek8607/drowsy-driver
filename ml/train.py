import csv
import time
from datetime import datetime

from tensorflow import keras

try:
    from ml import config
    from ml.dataset import load_splits
    from ml.model import build_cnn
except ImportError:
    import config
    from dataset import load_splits
    from model import build_cnn


def main():
    config.MODELS_DIR.mkdir(parents=True, exist_ok=True)
    (X_tr, y_tr), (X_val, y_val), (X_te, y_te) = load_splits()
    print(f"train {len(y_tr)} | validation {len(y_val)} | test {len(y_te)}")

    model = build_cnn()
    model.summary()
    model.compile(
        optimizer=keras.optimizers.Adam(config.LEARNING_RATE),
        loss="binary_crossentropy",
        metrics=[
            "accuracy",
            keras.metrics.Precision(name="precision"),
            keras.metrics.Recall(name="recall"),
        ],
    )

    model_path = config.MODELS_DIR / "eye_cnn.keras"
    callbacks = [
        keras.callbacks.EarlyStopping(monitor="val_loss", patience=4, restore_best_weights=True),
        keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=2),
        keras.callbacks.ModelCheckpoint(model_path, monitor="val_loss", save_best_only=True),
        keras.callbacks.CSVLogger(config.MODELS_DIR / "training_log.csv"),
    ]

    start = time.time()
    history = model.fit(
        X_tr, y_tr,
        validation_data=(X_val, y_val),
        epochs=config.MAX_EPOCHS,
        batch_size=config.BATCH_SIZE,
        callbacks=callbacks,
    )
    minutes = (time.time() - start) / 60

    pred = (model.predict(X_te, verbose=0).ravel() >= 0.5).astype(int)
    tp = int(((pred == 1) & (y_te == 1)).sum())
    tn = int(((pred == 0) & (y_te == 0)).sum())
    fp = int(((pred == 1) & (y_te == 0)).sum())
    fn = int(((pred == 0) & (y_te == 1)).sum())
    accuracy = (tp + tn) / len(y_te)
    precision = tp / max(tp + fp, 1)
    recall = tp / max(tp + fn, 1)

    print("\n=== TEST RESULTS ===")
    print(f"accuracy  {accuracy:.3f}")
    print(f"recall    {recall:.3f}   (of the really closed eyes, how many we caught)")
    print(f"precision {precision:.3f}   (of the 'closed' alarms, how many were right)")
    print(f"confusion: caught closed={tp}, missed closed={fn}, false alarms={fp}, correct open={tn}")
    print(f"time: {minutes:.1f} min, epochs run: {len(history.history['loss'])}")

    log = config.MODELS_DIR / "experiments.csv"
    is_new = not log.exists()
    with open(log, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if is_new:
            writer.writerow([
                "time", "img_size", "per_class", "filters", "dense", "dropout",
                "lr", "batch", "epochs_run", "accuracy", "precision", "recall", "minutes"
            ])
        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M"), config.IMG_SIZE,
            config.MAX_PER_CLASS, config.FILTERS, config.DENSE_UNITS, config.DROPOUT,
            config.LEARNING_RATE, config.BATCH_SIZE, len(history.history["loss"]),
            round(accuracy, 4), round(precision, 4), round(recall, 4), round(minutes, 1)
        ])


if __name__ == "__main__":
    main()