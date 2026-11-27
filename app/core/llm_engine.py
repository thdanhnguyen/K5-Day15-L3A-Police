import os
import threading
from typing import Optional
from llama_cpp import Llama

DEFAULT_MODEL_PATH = "app/models/Qwen2.5-14B-Instruct-Q5_K_M.gguf"


class LocalLLMEngine:
    _instance: Optional[Llama] = None
    _lock = threading.Lock()

    @classmethod
    def get_llm(
        cls,
        model_path: str = DEFAULT_MODEL_PATH,
        n_gpu_layers: int = 0,
        n_ctx: int = 4096,
        n_threads: int = 4
    ) -> Llama:
        # Khởi tạo hoặc trả về instance Llama

        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    if not os.path.exists(model_path):
                        raise FileNotFoundError(f"Không tìm thấy model GGUF tại: {model_path}")

                    print(f"Khởi tạo instance Qwen: {model_path}...")
                    cls._instance = Llama(
                        model_path=model_path,
                        n_gpu_layers=n_gpu_layers,
                        n_ctx=n_ctx,
                        n_threads=n_threads,
                        verbose=False
                    )
                    print("Model Qwen đã nạp thành công vào bộ nhớ!")
        return cls._instance