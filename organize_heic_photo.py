from pathlib import Path
import shutil

# Konfigurasi path
SOURCE_DIR = Path(r"/path/ke/folder_foto")  # Folder utama berisi file .heic
JPEG_DIR = SOURCE_DIR / "jpeg"            # Folder hasil export .jpeg / .jpg
CONVERTED_DIR = SOURCE_DIR / "converted"  # Tujuan file .heic yang sudah di-convert
PART_PREFIX = "heic part "                # Hasil: "heic part 1", "heic part 2", ...
BATCH_SIZE = 100
DRY_RUN = True  # Ubah ke False untuk menjalankan pemindahan sebenarnya


def get_converted_stems(jpeg_dir: Path) -> set[str]:
    """Mengambil daftar nama file (tanpa ekstensi) yang sudah ada di folder jpeg."""
    if not jpeg_dir.exists():
        return set()

    valid_exts = {".jpg", ".jpeg"}
    return {
        item.stem.lower()
        for item in jpeg_dir.iterdir()
        if item.is_file() and item.suffix.lower() in valid_exts
    }


def move_file(src: Path, dst_dir: Path, dry_run: bool) -> None:
    """Memindahkan file dengan aman dan menghindari tabrakan nama."""
    dst_dir.mkdir(parents=True, exist_ok=True)
    target = dst_dir / src.name

    if target.exists():
        counter = 1
        while target.exists():
            target = dst_dir / f"{src.stem}_{counter}{src.suffix}"
            counter += 1

    if dry_run:
        print(f"[DRY-RUN] {src.name} -> {target.relative_to(SOURCE_DIR)}")
    else:
        shutil.move(str(src), str(target))


def organize_heic() -> None:
    if not SOURCE_DIR.exists():
        raise FileNotFoundError(f"Folder sumber tidak ditemukan: {SOURCE_DIR}")

    converted_stems = get_converted_stems(JPEG_DIR)

    # Ambil file .heic langsung di folder sumber (bukan sub-folder part/converted)
    heic_files = sorted(
        [
            item
            for item in SOURCE_DIR.iterdir()
            if item.is_file() and item.suffix.lower() == ".heic"
        ],
        key=lambda p: p.name.lower(),
    )

    already_converted: list[Path] = []
    unconverted: list[Path] = []

    for heic in heic_files:
        if heic.stem.lower() in converted_stems:
            already_converted.append(heic)
        else:
            unconverted.append(heic)

    print(f"Total .heic ditemukan : {len(heic_files)}")
    print(f"Sudah di-convert      : {len(already_converted)}")
    print(f"Belum di-convert      : {len(unconverted)}")
    print("-" * 45)

    # 1. Pindahkan yang sudah di-convert ke folder "converted"
    for file_path in already_converted:
        move_file(file_path, CONVERTED_DIR, DRY_RUN)

    # 2. Bagi yang belum di-convert ke folder "heic part 1", "heic part 2", dst.
    for index, file_path in enumerate(unconverted):
        part_number = (index // BATCH_SIZE) + 1
        part_dir = SOURCE_DIR / f"{PART_PREFIX}{part_number}"
        move_file(file_path, part_dir, DRY_RUN)

    total_parts = (len(unconverted) + BATCH_SIZE - 1) // BATCH_SIZE if unconverted else 0
    print("-" * 45)
    print(f"Jumlah folder part    : {total_parts}")
    if DRY_RUN:
        print("Catatan: DRY_RUN masih True. Ubah menjadi DRY_RUN = False untuk eksekusi.")


if __name__ == "__main__":
    organize_heic()