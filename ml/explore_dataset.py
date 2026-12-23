import random
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

IMG_EXT = {".png", ".jpg", ".jpeg", ".bmp"}
MRL = re.compile(r"^s(\d+)_(\d+)_(\d)_(\d)_(\d)_(\d)_(\d)_(\d+)", re.I)


def guess_label(rel_path: Path) -> str:
    m = MRL.match(rel_path.name)
    if m:
        return "open" if m.group(5) == "1" else "closed"
    text = "/".join(part.lower() for part in rel_path.parts)
    if "close" in text:
        return "closed"
    if "open" in text:
        return "open"
    return "unknown"


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python explore_dataset.py <dataset folder>")
        return
    root = Path(sys.argv[1])
    files = [p for p in root.rglob("*") if p.suffix.lower() in IMG_EXT]
    print(f"Images found: {len(files)}")
    if not files:
        return

    tops = Counter(
        p.relative_to(root).parts[0] if len(p.relative_to(root).parts) > 1 else "(root)"
        for p in files
    )
    print("\nTop-level folders:")
    for name, count in tops.most_common(10):
        print(f"  {name}: {count}")
    labels = Counter(guess_label(p.relative_to(root)) for p in files)
    print("\nLabels (guessed from names/folders):", dict(labels))

    matches = [MRL.match(p.name) for p in files]
    ok = [m for m in matches if m]
    print(f"\nNames matching the MRL pattern: {len(ok)}/{len(files)}")
    if ok:
        print("Subjects:", len({m.group(1) for m in ok}))
        fields = {3: "gender", 4: "glasses", 6: "reflections", 7: "lighting", 8: "sensor id"}
        for group, name in fields.items():
            print(f"  {name}:", dict(Counter(m.group(group) for m in ok)))
    else:
        print("Example names:", [p.name for p in random.sample(files, min(5, len(files)))])

    random.seed(0)
    sample = random.sample(files, min(300, len(files)))
    sizes, modes, means, gray_like = Counter(), Counter(), [], 0
    for p in sample:
        with Image.open(p) as im:
            sizes[im.size] += 1
            modes[im.mode] += 1
            rgb = np.asarray(im.convert("RGB"), dtype=np.float32)
        means.append(float(rgb.mean()))
        if (np.abs(rgb[..., 0] - rgb[..., 1]).mean() < 2
                and np.abs(rgb[..., 1] - rgb[..., 2]).mean() < 2):
            gray_like += 1
    print(f"\nImage sizes (sample of {len(sample)}):", sizes.most_common(5))
    print("Color modes:", dict(modes))
    print(f"Look grayscale (R=G=B): {gray_like}/{len(sample)}")
    print(f"Mean brightness: avg {np.mean(means):.0f}, min {min(means):.0f}, max {max(means):.0f} (0-255)")

    def pick(label: str, k: int):
        pool = [p for p in files if guess_label(p.relative_to(root)) == label]
        return random.sample(pool, min(k, len(pool)))

    chosen = pick("open", 16) + pick("closed", 16)
    if not chosen:
        chosen = random.sample(files, min(32, len(files)))
    tile, cols = 96, 8
    rows = (len(chosen) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tile, rows * tile))
    for i, p in enumerate(chosen):
        with Image.open(p) as im:
            sheet.paste(im.convert("RGB").resize((tile, tile)), ((i % cols) * tile, (i // cols) * tile))
    sheet.save("dataset_samples.png")
    print("\nSaved dataset_samples.png (top rows = open, bottom rows = closed, if labels were found)")


if __name__ == "__main__":
    main()