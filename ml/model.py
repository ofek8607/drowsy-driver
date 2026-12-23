from tensorflow import keras
from tensorflow.keras import layers

try:
    from ml import config
except ImportError:
    import config


def build_cnn():
    inputs = keras.Input(shape=(config.IMG_SIZE, config.IMG_SIZE, 1))

    x = layers.RandomRotation(0.05)(inputs)
    x = layers.RandomTranslation(0.05, 0.05)(x)
    x = layers.RandomContrast(0.2)(x)

    x = layers.Rescaling(1.0 / 255)(x)

    for filters in config.FILTERS:
        x = layers.Conv2D(filters, 3, padding="same", activation="relu")(x)
        x = layers.MaxPooling2D()(x)

    x = layers.Flatten()(x)
    x = layers.Dropout(config.DROPOUT)(x)
    x = layers.Dense(config.DENSE_UNITS, activation="relu")(x)
    outputs = layers.Dense(1, activation="sigmoid")(x)
    return keras.Model(inputs, outputs, name="eye_cnn")