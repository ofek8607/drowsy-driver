import random
from pathlib import Path

import numpy as np
from PIL import Image

try:
    from ml import config
    from ml.preprocess import to_model_input
except ImportError:
    import config
    from preprocess import to_model_input

IMG_EXT = {".png", ".jpg", ".jpeg", ".bmp"}
CLOSED, OPEN = 1, 0


def guess_label(rel_path: Path):
    for part in list(reversed(rel_path.parts[:-1])) + [rel_path.name]:
        low = part.lower()
        if "close" in low:
            return CLOSED
        if "open" in low:
            return OPEN
    return None


def collect_files(root: Path):
    closed, opened = [], []
    for p in root.rglob("*"):
        if p.suffix.lower() in IMG_EXT:
            label = guess_label(p.relative_to(root))
            if label == CLOSED:
                closed.append(p)
            elif label == OPEN:
                opened.append(p)
    return closed, opened


def _load_balanced(closed, opened, max_per_class: int, seed: int):
    if not closed or not opened:
        raise SystemExit(
            "Could not find both classes. Check folder names contain 'open' / 'close'."
        )
    rng = random.Random(seed)
    closed = list(closed)
    opened = list(opened)
    rng.shuffle(closed)
    rng.shuffle(opened)
    n = min(max_per_class, len(closed), len(opened))
    print(f"Using {n} pictures per class (balanced).")

    paths = closed[:n] + opened[:n]
    labels = np.array([CLOSED] * n + [OPEN] * n, dtype=np.float32)

    arrays = []
    for i, p in enumerate(paths, 1):
        with Image.open(p) as im:
            arrays.append(to_model_input(im))
        if i % 2000 == 0:
            print(f"  loaded {i}/{len(paths)}")

    X = np.stack(arrays)
    order = np.random.default_rng(seed).permutation(len(labels))
    return X[order], labels[order]


def load_splits():
    config.CACHE_DIR.mkdir(parents=True, exist_ok=True)

    train_dir = config.DATA_DIR / "train"
    val_dir = config.DATA_DIR / "val"
    test_dir = config.DATA_DIR / "test"

    if train_dir.is_dir() and val_dir.is_dir() and test_dir.is_dir():
        cache = config.CACHE_DIR / f"splits_{config.IMG_SIZE}px_{config.MAX_PER_CLASS}perclass.npz"
        if cache.exists():
            d = np.load(cache)
            print(f"Loaded cached splits: {cache.name}")
            return (d["X_tr"], d["y_tr"]), (d["X_va"], d["y_va"]), (d["X_te"], d["y_te"])

        tr_c, tr_o = collect_files(train_dir)
        va_c, va_o = collect_files(val_dir)
        te_c, te_o = collect_files(test_dir)

        print(f"train: closed={len(tr_c)}, open={len(tr_o)}")
        print(f"val:   closed={len(va_c)}, open={len(va_o)}")
        print(f"test:  closed={len(te_c)}, open={len(te_o)}")

        X_tr, y_tr = _load_balanced(tr_c, tr_o, config.MAX_PER_CLASS, config.SEED)
        X_va, y_va = _load_balanced(va_c, va_o, max(1, config.MAX_PER_CLASS // 4), config.SEED + 1)
        X_te, y_te = _load_balanced(te_c, te_o, max(1, config.MAX_PER_CLASS // 4), config.SEED + 2)

        np.savez_compressed(
            cache, X_tr=X_tr, y_tr=y_tr, X_va=X_va, y_va=y_va, X_te=X_te, y_te=y_te
        )
        return (X_tr, y_tr), (X_va, y_va), (X_te, y_te)

    cache = config.CACHE_DIR / f"eyes_{config.IMG_SIZE}px_{config.MAX_PER_CLASS}perclass.npz"
    if cache.exists():
        data = np.load(cache)
        X, y = data["X"], data["y"]
        print(f"Loaded cached arrays: {cache.name}")
    else:
        closed, opened = collect_files(config.DATA_DIR)
        print(f"Found {len(closed)} closed and {len(opened)} open pictures in {config.DATA_DIR}")
        X, y = _load_balanced(closed, opened, config.MAX_PER_CLASS, config.SEED)
        np.savez_compressed(cache, X=X, y=y)

    n_train = int(len(y) * config.TRAIN_FRAC)
    n_val = int(len(y) * config.VAL_FRAC)
    return (
        (X[:n_train], y[:n_train]),
        (X[n_train:n_train + n_val], y[n_train:n_train + n_val]),
        (X[n_train + n_val:], y[n_train + n_val:]),
    )