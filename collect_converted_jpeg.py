from pathlib import Path
import shutil

# Root folder tempat folder "heic part x" dan folder tujuan "jpeg" berada
ROOT_DIR = Path(r"E:\pictures\iphone\2025\12December")
TARGET_JPEG_DIR = ROOT_DIR / "jpeg"
PART_PREFIX = "heic part "
SOURCE_SUBDIR_NAME = "JPEG"
VALID_EXTS = {".jpg", ".jpeg"}  # Kosongkan set ini jika ingin memindahkan semua file di folder JPEG
DRY_RUN = True  # Ubah ke False untuk menjalankan pemindahan sebenarnya


def move_file_safely(src: Path, dst_dir: Path, dry_run: bool) -> None:
    """Memindahkan file ke dst_dir tanpa menimpa file yang sudah ada."""
    dst_dir.mkdir(parents=True, exist_ok=True)
    target = dst_dir / src.name

    counter = 1
    while target.exists():
        target = dst_dir / f"{src.stem}_{counter}{src.suffix}"
        counter += 1

    if dry_run:
        print(f"[DRY-RUN] {src.relative_to(ROOT_DIR)} -> {target.relative_to(ROOT_DIR)}")
    else:
        shutil.move(str(src), str(target))


def find_part_jpeg_dirs(root_dir: Path) -> list[Path]:
    """Mencari subfolder JPEG/jpeg di dalam setiap folder 'heic part x'."""
    part_dirs = sorted(
        [
            item
            for item in root_dir.iterdir()
            if item.is_dir() and item.name.lower().startswith(PART_PREFIX.lower())
        ],
        key=lambda p: p.name.lower(),
    )

    jpeg_subfolders: list[Path] = []
    for part_dir in part_dirs:
        for child in part_dir.iterdir():
            if child.is_dir() and child.name.lower() == SOURCE_SUBDIR_NAME.lower():
                jpeg_subfolders.append(child)

    return jpeg_subfolders


def collect_jpegs() -> None:
    if not ROOT_DIR.exists():
        raise FileNotFoundError(f"Root folder tidak ditemukan: {ROOT_DIR}")

    jpeg_subfolders = find_part_jpeg_dirs(ROOT_DIR)
    total_moved = 0

    for sub_jpeg_dir in jpeg_subfolders:
        files = sorted(
            [
                f
                for f in sub_jpeg_dir.iterdir()
                if f.is_file() and (not VALID_EXTS or f.suffix.lower() in VALID_EXTS)
            ],
            key=lambda p: p.name.lower(),
        )

        for file_path in files:
            move_file_safely(file_path, TARGET_JPEG_DIR, DRY_RUN)
            total_moved += 1

    print("-" * 50)
    print(f"Folder 'heic part x/{SOURCE_SUBDIR_NAME}' ditemukan : {len(jpeg_subfolders)}")
    print(f"Total file dipindahkan                      : {total_moved}")
    if DRY_RUN:
        print("Catatan: DRY_RUN masih True. Ubah ke DRY_RUN = False untuk eksekusi.")


if __name__ == "__main__":
    collect_jpegs()