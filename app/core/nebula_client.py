import os
import time
import threading
from typing import Optional
from nebula3.gclient.net import ConnectionPool, Session
from nebula3.Config import Config


class NebulaGraphManager:
    _instance: Optional["NebulaGraphManager"] = None
    _lock = threading.Lock()

    def __init__(self):
        self.host = os.getenv("NEBULA_GRAPH_HOST") or os.getenv("NEBULA_HOST", "127.0.0.1")
        self.port = int(os.getenv("NEBULA_GRAPH_PORT") or os.getenv("NEBULA_PORT", 9669))
        self.user = os.getenv("NEBULA_USER", "root")
        self.password = os.getenv("NEBULA_PASSWORD", "nebula")
        self.space = os.getenv("NEBULA_SPACE", "legal_graph")

        config = Config()
        config.max_connection_pool_size = 20
        self.pool = ConnectionPool()
        if not self.pool.init([(self.host, self.port)], config):
            raise ConnectionError(f"Không thể kết nối NebulaGraph tại {self.host}:{self.port}")

    @classmethod
    def get_instance(cls) -> "NebulaGraphManager":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    def _ensure_space_and_schema(self, session: Session):
        """Tự động kiểm tra và khởi tạo SPACE cùng các TAGS/EDGES nếu chưa có"""
        print(f"[NebulaGraph] Đang kiểm tra và khởi tạo SPACE '{self.space}'...")
        
        # 1. Thêm host storage (nếu chưa có)
        session.execute('ADD HOSTS "nebula-storaged":9779;')
        time.sleep(1)

        # 2. Tạo SPACE
        create_space_query = f"""
        CREATE SPACE IF NOT EXISTS {self.space}(
            partition_num=10, 
            replica_factor=1, 
            vid_type=FIXED_STRING(128)
        );
        """
        for attempt in range(1, 6):
            res = session.execute(create_space_query)
            if res.is_succeeded():
                break
            print(f"[NebulaGraph] Đang đợi Storage sẵn sàng để tạo Space (lần {attempt}/5)...")
            time.sleep(3)

        # NebulaGraph cần vài giây để Metad và Storaged đồng bộ Space mới
        print(f"[NebulaGraph] Đang đồng bộ SPACE '{self.space}' với cụm lưu trữ (chờ 10s)...")
        time.sleep(10)

        # 3. USE SPACE
        for _ in range(5):
            res = session.execute(f"USE {self.space};")
            if res.is_succeeded():
                break
            time.sleep(2)

        # 4. Khởi tạo Tags
        session.execute(f"USE {self.space}; CREATE TAG IF NOT EXISTS LegalDocument(doc_name string, legal_rank int, issuer string);")
        session.execute(f"USE {self.space}; CREATE TAG IF NOT EXISTS LegalArticle(doc_id string, title string);")

        # 5. Khởi tạo Edges
        edge_types = ["PART_OF", "BASED_ON", "GUIDES", "AMENDS", "REPLACES", "REPEALS", "REFERENCES"]
        for edge_type in edge_types:
            session.execute(f"USE {self.space}; CREATE EDGE IF NOT EXISTS {edge_type}(detail string);")

        # Đợi 15 giây để metad đồng bộ schema Tags và Edges sang các node Storage qua heartbeat
        print(f"[NebulaGraph] Đang đợi cụm Storage đồng bộ schema Tags/Edges (chờ 15s)...")
        time.sleep(15)
        print(f"[NebulaGraph] Không gian '{self.space}' và toàn bộ Tags, Edges đã sẵn sàng.")

    # Mở Session, thực thi câu lệnh nGQL và tự động thu hồi Session
    def execute_query(self, query: str):
        session: Session = self.pool.get_session(self.user, self.password)
        try:
            use_res = session.execute(f"USE {self.space};")
            if not use_res.is_succeeded():
                # Nếu chưa chọn được space, tự động khởi tạo space và schema
                self._ensure_space_and_schema(session)
                use_res = session.execute(f"USE {self.space};")
                if not use_res.is_succeeded():
                    raise RuntimeError(f"Lỗi chọn SPACE '{self.space}': {use_res.error_msg()}")

            result = session.execute(query)
            if not result.is_succeeded():
                err_msg = result.error_msg()

                # Nếu gặp SemanticError: Space was not chosen, thử lại sau khi chọn space
                if "Space was not chosen" in err_msg:
                    self._ensure_space_and_schema(session)
                    session.execute(f"USE {self.space};")
                    result = session.execute(query)

                # Nếu Storage chưa kịp nhận Tag/Edge qua heartbeat, đợi 10s rồi thử lại
                elif "Tag not found" in err_msg or "Edge not found" in err_msg:
                    print(f"[NebulaGraph] Storage đang đồng bộ Tag/Edge, chờ 10s rồi thực thi lại...")
                    time.sleep(10)
                    session.execute(f"USE {self.space};")
                    result = session.execute(query)

                if not result.is_succeeded():
                    raise RuntimeError(f"Lỗi nGQL: {result.error_msg()} | Query: {query}")
            return result
        finally:
            session.release()
