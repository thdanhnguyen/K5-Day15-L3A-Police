import os
import sys
import time
from pathlib import Path
import urllib.request
import urllib.error

# Tat HF transfer va xet
os.environ["HF_HUB_DISABLE_XET"] = "1"
os.environ["HF_HUB_ENABLE_HF_TRANSFER"] = "0"

LOCAL_DIR = Path("app/models/bge-m3")

# Danh sach cac file thiet yeu cua BGE-M3 (Tong cong ~2.27 GB thay vi 4.5 GB)
# File trong so goc cua BAAI/bge-m3 la pytorch_model.bin (~2.27 GB)
REQUIRED_FILES = [
    "config.json",
    "config_sentence_transformers.json",
    "modules.json",
    "sentence_bert_config.json",
    "special_tokens_map.json",
    "tokenizer.json",
    "tokenizer_config.json",
    "sentencepiece.bpe.model",
    "1_Pooling/config.json",
    "pytorch_model.bin"
]

# Cac nguon tai du phong (HF Mirror, ModelScope va Hugging Face goc)
ENDPOINTS = [
    {
        "name": "Hugging Face Mirror",
        "url_template": "https://hf-mirror.com/BAAI/bge-m3/resolve/main/{path}"
    },
    {
        "name": "ModelScope Mirror",
        "url_template": "https://www.modelscope.cn/api/v1/models/BAAI/bge-m3/repo?Revision=master&FilePath={path}"
    },
    {
        "name": "Hugging Face Official",
        "url_template": "https://huggingface.co/BAAI/bge-m3/resolve/main/{path}"
    }
]

def format_size(bytes_num: int) -> str:
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_num < 1024.0:
            return f"{bytes_num:.2f} {unit}"
        bytes_num /= 1024.0
    return f"{bytes_num:.2f} TB"

def is_model_complete() -> bool:
    """Kiem tra xem cac file cot loi da co day du chua"""
    if not (LOCAL_DIR / "config.json").exists():
        return False
    safetensors = LOCAL_DIR / "model.safetensors"
    pytorch_bin = LOCAL_DIR / "pytorch_model.bin"
    has_weights = (safetensors.exists() and safetensors.stat().st_size > 1024 * 1024 * 1000) or \
                  (pytorch_bin.exists() and pytorch_bin.stat().st_size > 1024 * 1024 * 1000)
    return has_weights

def download_file_with_resume(rel_path: str, max_retries: int = 5) -> bool:
    dest_path = LOCAL_DIR / rel_path
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = dest_path.with_suffix(dest_path.suffix + ".part")

    # Neu file da ton tai hoan chinh, bo qua
    if dest_path.exists():
        size = dest_path.stat().st_size
        # Voi pytorch_model.bin can toi thieu 2GB
        if rel_path in ("model.safetensors", "pytorch_model.bin") and size > 2 * 1024 * 1024 * 1024:
            print(f"File da ton tai day du: {rel_path} ({format_size(size)})")
            return True
        elif rel_path not in ("model.safetensors", "pytorch_model.bin") and size > 0:
            print(f"File da ton tai: {rel_path} ({format_size(size)})")
            return True

    print(f"\nDang xu ly tai: {rel_path}")

    for endpoint in ENDPOINTS:
        url = endpoint["url_template"].format(path=rel_path)
        ep_name = endpoint["name"]
        print(f"Ket noi qua {ep_name}: {url}")

        for attempt in range(1, max_retries + 1):
            downloaded = 0
            if temp_path.exists():
                downloaded = temp_path.stat().st_size

            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            if downloaded > 0:
                headers["Range"] = f"bytes={downloaded}-"
                print(f"Tiep tuc tai tu vi tri: {format_size(downloaded)} (Lan thu {attempt}/{max_retries})")

            req = urllib.request.Request(url, headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=30) as response:
                    status_code = response.getcode()
                    content_length = response.headers.get("Content-Length")
                    total_size = downloaded + int(content_length) if content_length else None

                    # Mo file o che do append neu resume, write moi neu tai tu dau
                    mode = "ab" if (downloaded > 0 and status_code == 206) else "wb"
                    if mode == "wb":
                        downloaded = 0

                    chunk_size = 1024 * 1024  # 1 MB chunk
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

                # Kiem tra file sau khi tai thanh cong
                if temp_path.exists() and temp_path.stat().st_size > 0:
                    if dest_path.exists():
                        dest_path.unlink()
                    temp_path.rename(dest_path)
                    print(f"\nTai xong thanh cong: {rel_path} ({format_size(dest_path.stat().st_size)})")
                    return True

            except urllib.error.HTTPError as e:
                if e.code == 416:
                    # Range not satisfiable -> co the file da duoc tai xong
                    if temp_path.exists() and temp_path.stat().st_size > 0:
                        temp_path.rename(dest_path)
                        print(f"\nFile da san sang: {rel_path}")
                        return True
                print(f"\nLoi HTTP {e.code} tu {ep_name}: {e.reason}")
                time.sleep(2)
            except Exception as e:
                print(f"\nMat ket noi giua chung ({e}). Thu ket noi lai sau 3 giay...")
                time.sleep(3)

        print(f"Khong the tai {rel_path} qua {ep_name}, chuyen sang endpoint tiep theo...")

    return False

def download_bge_m3():
    LOCAL_DIR.mkdir(parents=True, exist_ok=True)

    if is_model_complete():
        print(f"Mo hinh BGE-M3 da co day du tai: {LOCAL_DIR.resolve()}")
        return str(LOCAL_DIR.resolve())

    print("Bat dau tai mo hinh BGE-M3 (ho tro tiep tuc tai resume khi dut mang)")
    print("Luu tai thu muc: " + str(LOCAL_DIR.resolve()))
    for file_name in REQUIRED_FILES:
        success = download_file_with_resume(file_name)
        if not success:
            raise RuntimeError(f"Khong the tai tap tin quan trong: {file_name}")

    if is_model_complete():
        print("Tat ca cac file mo hinh BGE-M3 da duoc tai thanh cong va kiem tra hop le!")
        return str(LOCAL_DIR.resolve())
    else:
        raise RuntimeError("Qua trinh tai hoan tat nhung file trong so khong dat dung kich thuoc yeu cau.")

if __name__ == "__main__":
    download_bge_m3()
