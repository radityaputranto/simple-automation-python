from datetime import datetime
from pathlib import Path
import re

# Opsional: install dulu dengan `pip install Pillow` jika ingin baca tanggal EXIF foto
try:
    from PIL import Image, ExifTags
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

# ================= KONFIGURASI =================
ROOT_DIR = Path(r"E:\pictures")  # Ganti dengan path folder utama fotografi Anda
DRY_RUN = True                    # Ubah ke False jika sudah yakin ingin me-rename
USE_EXIF = True                   # Prioritaskan tanggal jepret foto (EXIF) jika tersedia
PREFIX_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}\s+")
# =================================================

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp", ".heic"}
EXIF_DATE_TAGS = {"DateTimeOriginal", "DateTimeDigitized", "DateTime"}


def get_exif_date(file_path: Path) -> datetime | None:
    if not HAS_PIL or file_path.suffix.lower() not in IMAGE_EXTENSIONS:
        return None
    try:
        with Image.open(file_path) as img:
            exif = img.getexif()
            if not exif:
                return None
            tag_map = {ExifTags.TAGS.get(k, k): v for k, v in exif.items()}
            for tag in EXIF_DATE_TAGS:
                raw = tag_map.get(tag)
                if isinstance(raw, str):
                    # Format EXIF umumnya "YYYY:MM:DD HH:MM:SS"
                    return datetime.strptime(raw.strip(), "%Y:%m:%d %H:%M:%S")
    except Exception:
        return None
    return None


def get_file_created_date(file_path: Path) -> datetime:
    stat = file_path.stat()
    # Di Windows, st_ctime adalah creation time; di Unix/macOS, st_birthtime (jika ada) lebih akurat
    birth = getattr(stat, "st_birthtime", None)
    ts = birth if birth is not None else stat.st_ctime
    return datetime.fromtimestamp(ts)


def get_folder_date(folder: Path) -> datetime | None:
    # Ambil semua file di dalam folder (ubah ke rglob("*") jika ingin menyertakan subfolder)
    files = [p for p in folder.iterdir() if p.is_file() and not p.name.startswith(".")]
    if not files:
        return None

    dates: list[datetime] = []
    for f in files:
        dt = get_exif_date(f) if USE_EXIF else None
        if dt is None:
            dt = get_file_created_date(f)
        dates.append(dt)

    # Gunakan tanggal paling awal (earliest) di folder tersebut
    return min(dates)


def main() -> None:
    if not ROOT_DIR.exists() or not ROOT_DIR.is_dir():
        print(f"Folder tidak ditemukan: {ROOT_DIR}")
        return

    subfolders = sorted([p for p in ROOT_DIR.iterdir() if p.is_dir()])
    print(f"Mode: {'DRY RUN (simulasi)' if DRY_RUN else 'LIVE RENAME'}")
    print(f"Total subfolder ditemukan: {len(subfolders)}\n")

    for folder in subfolders:
        if PREFIX_PATTERN.match(folder.name):
            print(f"[SKIP] Sudah punya prefix tanggal: {folder.name}")
            continue

        dt = get_folder_date(folder)
        if dt is None:
            print(f"[SKIP] Tidak ada file di dalam folder: {folder.name}")
            continue

        prefix = dt.strftime("%Y-%m-%d ")
        new_name = f"{prefix}{folder.name}"
        target_path = folder.parent / new_name

        if target_path.exists():
            print(f"[KONFLIK] Tujuan sudah ada, dilewati: {new_name}")
            continue

        print(f"{'[PREVIEW]' if DRY_RUN else '[RENAME]'} {folder.name}  -->  {new_name}")
        if not DRY_RUN:
            folder.rename(target_path)


if __name__ == "__main__":
    main()