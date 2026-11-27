import os
import sys
import time
from pathlib import Path
import urllib.request
import urllib.error

VIETOCR_DIR = Path("app/models/vietocr")
WEIGHTS_PATH = VIETOCR_DIR / "vgg_transformer.pth"

# Danh sach cac nguon tai toc do cao tu Hugging Face Mirror va Official
SOURCES = [
    {
        "name": "Hugging Face Mirror",
        "url": "https://hf-mirror.com/DungHugging/vietocr-handwritten-finetune/resolve/main/transformerocr.pth"
    },
    {
        "name": "Hugging Face Official",
        "url": "https://huggingface.co/DungHugging/vietocr-handwritten-finetune/resolve/main/transformerocr.pth"
    }
]

def format_size(bytes_num: int) -> str:
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_num < 1024.0:
            return f"{bytes_num:.2f} {unit}"
        bytes_num /= 1024.0
    return f"{bytes_num:.2f} TB"

def download_vietocr_weights():
    VIETOCR_DIR.mkdir(parents=True, exist_ok=True)
    temp_path = WEIGHTS_PATH.with_suffix(".pth.part")

    if WEIGHTS_PATH.exists() and WEIGHTS_PATH.stat().st_size > 10 * 1024 * 1024:
        size_mb = WEIGHTS_PATH.stat().st_size / (1024 * 1024)
        print(f"File trong so VietOCR da ton tai: {WEIGHTS_PATH.resolve()} ({size_mb:.2f} MB)")
        return str(WEIGHTS_PATH.resolve())

    print("Bat dau tai trong so VietOCR VGG-Transformer (~140 MB)...")
    print(f"Luu tai: {WEIGHTS_PATH.resolve()}")

    for source in SOURCES:
        ep_name = source["name"]
        url = source["url"]
        print(f"\nKet noi qua {ep_name}: {url}")

        max_retries = 3
        for attempt in range(1, max_retries + 1):
            downloaded = 0
            if temp_path.exists():
                downloaded = temp_path.stat().st_size

            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            if downloaded > 0:
                headers["Range"] = f"bytes={downloaded}-"
                print(f"Tiep tuc tai tu: {format_size(downloaded)} (Lan thu {attempt}/{max_retries})")

            req = urllib.request.Request(url, headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=30) as response:
                    status_code = response.getcode()
                    content_length = response.headers.get("Content-Length")
                    total_size = downloaded + int(content_length) if content_length else None

                    mode = "ab" if (downloaded > 0 and status_code == 206) else "wb"
                    if mode == "wb":
                        downloaded = 0

                    chunk_size = 512 * 1024
                    start_time = time.time()
                    last_print = 0
                    session_bytes = 0

                    with open(temp_path, mode) as f:
                        while True:
                            chunk = response.read(chunk_size)
                            if not chunk:
                                break
                            f.write(chunk)
                            downloaded += len(chunk)
                            session_bytes += len(chunk)

                            now = time.time()
                            if now - last_print >= 0.5 or (total_size and downloaded >= total_size):
                                elapsed = now - start_time
                                speed = session_bytes / max(elapsed, 0.001)
                                if total_size:
                                    percent = (downloaded / total_size) * 100
                                    print(f"\r  Tien do: {percent:.1f}% ({format_size(downloaded)} / {format_size(total_size)}) - Toc do: {format_size(speed)}/s   ", end="", flush=True)
                                else:
                                    print(f"\r  Da tai: {format_size(downloaded)} - Toc do: {format_size(speed)}/s   ", end="", flush=True)
                                last_print = now

                if temp_path.exists() and temp_path.stat().st_size > 10 * 1024 * 1024:
                    if WEIGHTS_PATH.exists():
                        WEIGHTS_PATH.unlink()
                    temp_path.rename(WEIGHTS_PATH)
                    print(f"\nTai xong thanh cong VietOCR: {WEIGHTS_PATH.resolve()} ({format_size(WEIGHTS_PATH.stat().st_size)})")
                    return str(WEIGHTS_PATH.resolve())

            except urllib.error.HTTPError as e:
                print(f"\nLoi HTTP {e.code} tu {ep_name}: {e.reason}")
                time.sleep(2)
            except Exception as e:
                print(f"\nKet noi bi gian doan ({e}). Thu lai sau 3s...")
                time.sleep(3)

        print(f"Khong the tai tu {ep_name}, chuyen sang nguon tiep theo...")

    raise RuntimeError("Khong the tai file trong so VietOCR tu cac nguon Hugging Face!")

if __name__ == "__main__":
    download_vietocr_weights()
