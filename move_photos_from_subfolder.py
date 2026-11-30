from pathlib import Path
import shutil

# ================= KONFIGURASI =================
ROOT_DIR = Path(r"H:\Fotografi")  # Ganti dengan path folder utama Anda
DRY_RUN = True                    # Ubah ke False jika sudah siap memindahkan file
RECURSIVE = True                  # True = ambil sampai subfolder paling dalam; False = hanya subfolder tingkat 1
OTHERS_DIR_NAME = "others"        # Nama subfolder tujuan untuk file non-foto
# =================================================

PHOTO_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".gif", ".webp", ".heic",
    ".tif", ".tiff", ".bmp", ".raw", ".cr2", ".cr3", ".nef", ".arw", ".dng"
}


def get_unique_destination(dest_dir: Path, filename: str) -> Path:
    """Jika file dengan nama sama sudah ada di tujuan, buat nama unik seperti nama_1.ext."""
    candidate = dest_dir / filename
    if not candidate.exists():
        return candidate

    stem = candidate.stem
    suffix = candidate.suffix
    counter = 1
    while True:
        new_candidate = dest_dir / f"{stem}_{counter}{suffix}"
        if not new_candidate.exists():
            return new_candidate
        counter += 1


def main() -> None:
    if not ROOT_DIR.exists() or not ROOT_DIR.is_dir():
        print(f"Folder tidak ditemukan: {ROOT_DIR}")
        return

    others_dir = ROOT_DIR / OTHERS_DIR_NAME
    photo_moved = 0
    other_moved = 0

    for item in sorted(ROOT_DIR.iterdir()):
        # Lewati jika bukan folder atau merupakan folder tujuan 'others' itu sendiri
        if not item.is_dir() or item.resolve() == others_dir.resolve():
            continue

        files = item.rglob("*") if RECURSIVE else item.glob("*")

        for file_path in sorted(files):
            if not file_path.is_file():
                continue

            is_photo = file_path.suffix.lower() in PHOTO_EXTENSIONS
            target_folder = ROOT_DIR if is_photo else others_dir
            destination = get_unique_destination(target_folder, file_path.name)

            rel_source = file_path.relative_to(ROOT_DIR)
            rel_dest = destination.relative_to(ROOT_DIR)

            print(
                f"{'[PREVIEW]' if DRY_RUN else '[MOVE]'} "
                f"{rel_source}  -->  {rel_dest}"
            )

            if not DRY_RUN:
                target_folder.mkdir(parents=True, exist_ok=True)
                shutil.move(str(file_path), str(destination))

            if is_photo:
                photo_moved += 1
            else:
                other_moved += 1

    print(
        f"\nSelesai. {'Akan dipindahkan' if DRY_RUN else 'Dipindahkan'} — "
        f"Foto ke root: {photo_moved} | Non-foto ke '{OTHERS_DIR_NAME}': {other_moved}"
    )


if __name__ == "__main__":
    main()