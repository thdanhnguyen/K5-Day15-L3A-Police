import os
import re
import json
import time
import uuid
import threading
from typing import Dict, Any, List, Optional
from datetime import datetime

class EvaluationManager:
    _instance = None
    _lock = threading.Lock()

    def __init__(self):
        self.tasks: Dict[str, Dict[str, Any]] = {}
        self.active_threads: Dict[str, threading.Thread] = {}
        self.stop_signals: Dict[str, bool] = {}

    @classmethod
    def get_instance(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = EvaluationManager()
            return cls._instance

    @staticmethod
    def get_available_datasets() -> List[Dict[str, Any]]:
        """Lấy danh sách các tệp dataset có sẵn trong hệ thống"""
        search_paths = [
            "test/qa_test.json",
        ]
        available = []
        for p in search_paths:
            if os.path.exists(p):
                try:
                    size_mb = round(os.path.getsize(p) / (1024 * 1024), 2)
                    available.append({
                        "path": p,
                        "file_name": os.path.basename(p),
                        "size_mb": size_mb
                    })
                except Exception:
                    pass
        return available

    @staticmethod
    def load_dataset_summary(dataset_path: str = "test/qa_test.json") -> Dict[str, Any]:
        """Đọc và thống kê số lượng câu hỏi theo từng bộ luật"""
        if not os.path.exists(dataset_path):
            # Fallback path nếu đường dẫn tương đối không tìm thấy
            alt_path = os.path.join(os.getcwd(), dataset_path)
            if os.path.exists(alt_path):
                dataset_path = alt_path
            else:
                raise FileNotFoundError(f"Không tìm thấy file dataset: {dataset_path}")

        with open(dataset_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        if not isinstance(data, list):
            raise ValueError("Dữ liệu dataset phải là danh sách (list) các câu hỏi JSON.")

        laws_stat: Dict[str, int] = {}
        for item in data:
            law = item.get("law_name", "Khác").strip()
            laws_stat[law] = laws_stat.get(law, 0) + 1

        return {
            "total_samples": len(data),
            "dataset_path": dataset_path,
            "laws": [
                {"name": law_name, "count": count}
                for law_name, count in sorted(laws_stat.items(), key=lambda x: x[1], reverse=True)
            ]
        }

    @staticmethod
    def _normalize_article_id(art_str: str) -> str:
        """Chuẩn hóa mã điều để so khớp (Ví dụ: 'Điều 1.' -> 'điều 1')"""
        if not art_str:
            return ""
        s = art_str.strip().lower()
        s = re.sub(r'[\.:,\s]+$', '', s)
        s = re.sub(r'\s+', ' ', s)
        return s

    @staticmethod
    def _is_doc_match(expected_law: str, candidate_doc_name: str) -> bool:
        """Kiểm tra tên văn bản trích xuất có khớp với bộ luật mong đợi hay không"""
        if not expected_law or not candidate_doc_name:
            return False
        
        # Bỏ dấu câu và chuyển chữ thường
        exp_clean = expected_law.lower()
        cand_clean = candidate_doc_name.lower().replace("_", " ")

        # Các từ khóa cốt lõi
        keywords_map = {
            "dân sự": ["dan su", "dân sự"],
            "hình sự": ["hinh su", "hình sự"],
            "doanh nghiệp": ["doanh nghiep", "doanh nghiệp"],
            "hôn nhân": ["hon nhan", "hôn nhân"],
            "lao động": ["lao dong", "lao động"]
        }

        for core_key, variants in keywords_map.items():
            if any(v in exp_clean for v in variants):
                if any(v in cand_clean for v in variants):
                    return True

        return exp_clean in cand_clean or cand_clean in exp_clean

    def start_batch_evaluation(
        self,
        dataset_path: str = "test/qa_test.json",
        selected_law: Optional[str] = None,
        limit_samples: int = 10,
        enable_ai_generator: bool = False
    ) -> str:
        """Khởi động tiến trình test hàng loạt trong luồng nền (background thread)"""
        task_id = uuid.uuid4().hex[:12]

        with open(dataset_path, "r", encoding="utf-8") as f:
            all_samples = json.load(f)

        # Lọc theo bộ luật được chọn
        if selected_law and selected_law != "ALL":
            filtered_samples = [s for s in all_samples if s.get("law_name") == selected_law]
        else:
            filtered_samples = all_samples

        if limit_samples and limit_samples > 0:
            target_samples = filtered_samples[:limit_samples]
        else:
            target_samples = filtered_samples

        total = len(target_samples)
        if total == 0:
            raise ValueError("Không tìm thấy mẫu nào phù hợp với bộ luật đã chọn.")

        # Khởi tạo trạng thái tác vụ
        self.stop_signals[task_id] = False
        self.tasks[task_id] = {
            "task_id": task_id,
            "status": "RUNNING",
            "selected_law": selected_law or "Tất cả bộ luật",
            "dataset_path": dataset_path,
            "enable_ai_generator": enable_ai_generator,
            "total_samples": total,
            "completed_samples": 0,
            "article_hit_count": 0,
            "doc_hit_count": 0,
            "exact_match_count": 0,
            "hit_rate": 0.0,
            "doc_rate": 0.0,
            "average_latency": 0.0,
            "started_at": datetime.now().strftime("%H:%M:%S"),
            "completed_at": None,
            "results": []
        }

        # Khởi chạy Worker Thread
        thread = threading.Thread(
            target=self._run_evaluation_worker,
            args=(task_id, target_samples, enable_ai_generator),
            daemon=True
        )
        self.active_threads[task_id] = thread
        thread.start()

        return task_id

    def stop_evaluation(self, task_id: str) -> bool:
        """Dừng tiến trình test hàng loạt"""
        if task_id in self.stop_signals:
            self.stop_signals[task_id] = True
            if task_id in self.tasks:
                self.tasks[task_id]["status"] = "STOPPED"
            return True
        return False

    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Lấy tiến độ và kết quả thời gian thực của tác vụ"""
        return self.tasks.get(task_id)

    def _run_evaluation_worker(
        self,
        task_id: str,
        samples: List[Dict[str, Any]],
        enable_ai_generator: bool
    ):
        """Worker gửi từng câu hỏi benchmark qua Celery Query Worker để dùng chung 1 model trên GPU/RAM"""
        from app.workers.query_worker import evaluate_single_query_task

        total = len(samples)
        total_latency = 0.0

        for idx, sample in enumerate(samples):
            if self.stop_signals.get(task_id, False):
                print(f"[EVAL {task_id}] Đã dừng theo yêu cầu tại câu {idx}/{total}.")
                break

            q_id = sample.get("id", f"sample_{idx+1}")
            question = sample.get("question", "").strip()
            exp_law = sample.get("law_name", "").strip()
            exp_article = sample.get("law_id", "").strip()
            exp_content = sample.get("law_content", "").strip()

            t0 = time.time()
            retrieved_chunks = []
            graph_warnings = []
            graph_relations = []
            graph_context = ""
            search_query = ""
            ai_answer = ""
            error_msg = None

            try:
                # Gửi sang Query Worker (dùng chung BGE-M3 + Reranker đã nạp sẵn, không nạp trùng vào container API)
                async_res = evaluate_single_query_task.delay(
                    question=question,
                    enable_ai_generator=enable_ai_generator
                )
                while not async_res.ready():
                    if self.stop_signals.get(task_id, False):
                        async_res.revoke(terminate=False)
                        break
                    if time.time() - t0 > 180:
                        raise TimeoutError("Query Worker xử lý quá 180 giây.")
                    time.sleep(0.3)

                if self.stop_signals.get(task_id, False):
                    print(f"[EVAL {task_id}] Đã dừng theo yêu cầu tại câu {idx}/{total}.")
                    break

                pipe_out = async_res.get(timeout=10)
                retrieved_chunks = pipe_out.get("retrieved_chunks", [])
                graph_warnings = pipe_out.get("graph_warnings", [])
                graph_relations = pipe_out.get("graph_relations", [])
                graph_context = pipe_out.get("graph_context", "")
                search_query = pipe_out.get("search_query", "") or ""
                ai_answer = pipe_out.get("ai_answer", "") or ""
            except Exception as e:
                error_msg = str(e)

            elapsed = round(time.time() - t0, 3)
            total_latency += elapsed

            # 3. Chấm điểm khớp điều luật và văn bản
            norm_exp_art = self._normalize_article_id(exp_article)
            article_hit = False
            doc_hit = False
            matched_chunk = None

            top_results_summary = []
            for c in retrieved_chunks:
                c_art = c.get("article_id") or ""
                c_doc = c.get("doc_name") or ""
                norm_c_art = self._normalize_article_id(c_art)
                
                is_art_match = bool(norm_exp_art and (norm_exp_art == norm_c_art or norm_exp_art in norm_c_art or norm_c_art in norm_exp_art))
                is_d_match = self._is_doc_match(exp_law, c_doc)

                if is_art_match:
                    article_hit = True
                    matched_chunk = c
                if is_d_match:
                    doc_hit = True

                top_results_summary.append({
                    "article_id": c_art,
                    "article_title": c.get("article_title", ""),
                    "doc_name": c_doc,
                    "rerank_score": c.get("rerank_score", 0.0),
                    "content": (c.get("content") or c.get("enriched_context") or "").strip(),
                    "is_article_match": is_art_match,
                    "is_doc_match": is_d_match
                })

            exact_match = article_hit and doc_hit

            status_label = "CHƯA ĐẠT"
            if exact_match:
                status_label = "ĐẠT (Khớp cả Điều & Luật)"
            elif article_hit:
                status_label = "ĐẠT (Khớp Điều luật)"
            elif doc_hit:
                status_label = "GẦN ĐÚNG (Khớp Bộ luật)"

            # Ghi nhận kết quả câu này
            result_item = {
                "index": idx + 1,
                "id": q_id,
                "question": question,
                "expected_law": exp_law,
                "expected_article": exp_article,
                "expected_content": exp_content,
                "retrieved_count": len(retrieved_chunks),
                "top_retrievals": top_results_summary[:5],
                "search_query": search_query,
                "graph_used": True,
                "graph_warnings": graph_warnings,
                "graph_relations": graph_relations,
                "graph_context": graph_context,
                "article_hit": article_hit,
                "doc_hit": doc_hit,
                "exact_match": exact_match,
                "status_label": status_label,
                "latency_sec": elapsed,
                "ai_answer": ai_answer,
                "error": error_msg
            }

            # Cập nhật số liệu vào Task
            with EvaluationManager._lock:
                task = self.tasks[task_id]
                task["results"].append(result_item)
                task["completed_samples"] = idx + 1
                if article_hit:
                    task["article_hit_count"] += 1
                if doc_hit:
                    task["doc_hit_count"] += 1
                if exact_match:
                    task["exact_match_count"] += 1

                task["hit_rate"] = round((task["article_hit_count"] / task["completed_samples"]) * 100, 1)
                task["doc_rate"] = round((task["doc_hit_count"] / task["completed_samples"]) * 100, 1)
                task["average_latency"] = round(total_latency / task["completed_samples"], 2)

            print(f"[EVAL {task_id}] Câu {idx+1}/{total} ({elapsed}s) -> {status_label}" + (f" | Lỗi: {error_msg}" if error_msg else ""))

        # Khi kết thúc vòng lặp
        with EvaluationManager._lock:
            task = self.tasks[task_id]
            if task["status"] == "RUNNING":
                task["status"] = "COMPLETED"
            task["completed_at"] = datetime.now().strftime("%H:%M:%S")
