import os
from pathlib import Path
from huggingface_hub import hf_hub_download

# Cấu hình Repository và File GGUF chuẩn
REPO_ID = "bartowski/Qwen2.5-14B-Instruct-GGUF"
FILENAME = "Qwen2.5-14B-Instruct-Q5_K_M.gguf"
SAVE_DIR = Path("app/models")

def download_qwen_gguf():
    SAVE_DIR.mkdir(parents=True, exist_ok=True)
    destination_file = SAVE_DIR / FILENAME

    if destination_file.exists():
        print(f" File model đã tồn tại tại: {destination_file}")
        return str(destination_file)

    print(f"Bắt đầu tải model '{FILENAME}' từ repo '{REPO_ID}'...")

    downloaded_path = hf_hub_download(
        repo_id=REPO_ID,
        filename=FILENAME,
        local_dir=SAVE_DIR,
        local_dir_use_symlinks=False,  # Lưu trực tiếp file vật lý, không tạo symlink
        resume_download=True
    )

    print(f"\nTải thành công! Đường dẫn file: {downloaded_path}")
    return downloaded_path


if __name__ == "__main__":
    download_qwen_gguf()