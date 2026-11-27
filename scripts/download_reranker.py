import os
from pathlib import Path
from huggingface_hub import snapshot_download

os.environ["HF_HUB_DISABLE_XET"] = "1"
os.environ["HF_HUB_ENABLE_HF_TRANSFER"] = "0"

REPO_ID = "BAAI/bge-reranker-v2-m3"
LOCAL_DIR = Path("app/models/bge-reranker-v2-m3")

def download_reranker():
    LOCAL_DIR.mkdir(parents=True, exist_ok=True)
    marker_file = LOCAL_DIR / "config.json"
    
    if marker_file.exists():
        print(f"File model da ton tai tai: {LOCAL_DIR}")
        return str(LOCAL_DIR)

    print(f"Dang tai mo hinh Reranker tu '{REPO_ID}' ve '{LOCAL_DIR}'...")
    snapshot_download(
        repo_id=REPO_ID,
        local_dir=LOCAL_DIR,
        local_dir_use_symlinks=False,
        resume_download=True
    )
    print(f"Da tai hoan tat mo hinh Reranker tai: {LOCAL_DIR}")
    return str(LOCAL_DIR)

if __name__ == "__main__":
    download_reranker()
