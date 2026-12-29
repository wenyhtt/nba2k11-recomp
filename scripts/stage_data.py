"""Copy only the six data files from the verified disc, without replacing existing files."""
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DISC = "6f44e5696e67d86f272d4253b02d7d2ea4b340bc16793d1263f4677bedc05fd7"
# XDVDFS sectors and lengths for this exact disc image.
FILES = {
    "0A": (1773220, 21946368),
    "1A": (21625, 1761607680),
    "1B": (881785, 1761607680),
    "1C": (1783936, 1761607680),
    "1D": (2644096, 1697396736),
    "nxeart": (1741945, 1236992),
}


def main():
    folder = ROOT / "private"
    if folder.is_symlink() or not (folder / "default.xex").is_file():
        raise SystemExit("Expected private/default.xex in a local directory")
    with (ROOT / "game.iso").open("rb") as iso:
        digest = hashlib.sha256()
        for chunk in iter(lambda: iso.read(8 << 20), b""):
            digest.update(chunk)
        if digest.hexdigest() != DISC:
            raise SystemExit("Unexpected ISO; refusing to use fixed sector offsets")
        for name, (sector, length) in FILES.items():
            path = folder / name
            iso.seek(0xFD90000 + sector * 2048)
            if path.is_symlink():
                raise SystemExit(f"Refusing symlink: {path}")
            existing = path.exists()
            with path.open("rb" if existing else "xb") as output:
                remaining = length
                while remaining:
                    block = iso.read(min(remaining, 8 << 20))
                    if not block:
                        raise EOFError(name)
                    if existing:
                        if output.read(len(block)) != block:
                            raise SystemExit(f"Existing data differs: {name}")
                    else:
                        output.write(block)
                    remaining -= len(block)
                if existing and output.read(1):
                    raise SystemExit(f"Existing file too long: {name}")
            print("Verified" if existing else "Staged", name, length)


if __name__ == "__main__":
    main()
