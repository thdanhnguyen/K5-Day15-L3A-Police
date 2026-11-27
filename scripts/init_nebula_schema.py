import os
import time
from dotenv import load_dotenv
from nebula3.gclient.net import ConnectionPool
from nebula3.Config import Config

load_dotenv()

NEBULA_HOST = os.getenv("NEBULA_HOST", "nebula-graphd")
NEBULA_PORT = int(os.getenv("NEBULA_PORT", 9669))
NEBULA_USER = os.getenv("NEBULA_USER", "root")
NEBULA_PASSWORD = os.getenv("NEBULA_PASSWORD", "nebula")
NEBULA_SPACE = os.getenv("NEBULA_SPACE", "legal_graph")

def get_nebula_pool():
    config = Config()
    config.max_connection_pool_size = 10
    pool = ConnectionPool()
    actual_host = "127.0.0.1" if NEBULA_HOST == "nebula-graphd" and not os.path.exists("/.dockerenv") else NEBULA_HOST
    if not pool.init([(actual_host, NEBULA_PORT)], config):
        raise ConnectionError(f"Không thể kết nối tới NebulaGraph tại {NEBULA_HOST}:{NEBULA_PORT}")
    return pool

def init_schema():
    pool = get_nebula_pool()
    session = pool.get_session(NEBULA_USER, NEBULA_PASSWORD)

    print("Đang kiểm tra và cấu hình Storage Host trên NebulaGraph...")
    # Tự động add host phòng hờ cụm chưa tự nhận diện
    session.execute('ADD HOSTS "nebula-storaged":9779;')
    time.sleep(5)

    print(f"Kết nối thành công tới NebulaGraph. Đang kiểm tra/tạo SPACE '{NEBULA_SPACE}'...")

    # Cơ chế Retry phòng hờ trường hợp storaged chưa kịp đăng ký heartbeat với metad
    create_space_query = f"""
    CREATE SPACE IF NOT EXISTS {NEBULA_SPACE}(
        partition_num=10, 
        replica_factor=1, 
        vid_type=FIXED_STRING(128)
    );
    """
    
    success = False
    for attempt in range(1, 6):
        res = session.execute(create_space_query)
        if res.is_succeeded():
            success = True
            break
        else:
            print(f"Lần thử {attempt}/5 thất bại: {res.error_msg()}. Đang đợi 5s để Storaged sẵn sàng...")
            time.sleep(5)
            
    if not success:
        raise RuntimeError("Không thể tạo SPACE do cụm NebulaGraph chưa sẵn sàng storage host (Host not enough!).")

    print(f"Đã tạo SPACE '{NEBULA_SPACE}'. Chờ 15s để ổn định hệ thống...")
    time.sleep(15)

    # Tạo các Vertex TAGS nút Thực thể
    tag_queries = [
    f"USE {NEBULA_SPACE}; CREATE TAG IF NOT EXISTS LegalDocument(doc_name string, legal_rank int, issuer string);",
    f"USE {NEBULA_SPACE}; CREATE TAG IF NOT EXISTS LegalArticle(doc_id string, title string);"
]

    for q in tag_queries:
        res = session.execute(q)
        if not res.is_succeeded():
            print(f"Lỗi tạo Tag: {res.error_msg()}")
    print("Đã tạo xong các Tags: LegalDocument, LegalArticle")

    # Tạo các Cạnh (Edge Types) chuẩn hóa
    edge_queries = [
        f"USE {NEBULA_SPACE}; CREATE EDGE IF NOT EXISTS PART_OF(detail string);",
        f"USE {NEBULA_SPACE}; CREATE EDGE IF NOT EXISTS BASED_ON(detail string);",
        f"USE {NEBULA_SPACE}; CREATE EDGE IF NOT EXISTS GUIDES(detail string);",
        f"USE {NEBULA_SPACE}; CREATE EDGE IF NOT EXISTS AMENDS(detail string);",
        f"USE {NEBULA_SPACE}; CREATE EDGE IF NOT EXISTS REPLACES(detail string);",
        f"USE {NEBULA_SPACE}; CREATE EDGE IF NOT EXISTS REPEALS(detail string);",
        f"USE {NEBULA_SPACE}; CREATE EDGE IF NOT EXISTS REFERENCES(detail string);"
    ]

    for q in edge_queries:
        res = session.execute(q)
        if not res.is_succeeded():
            print(f"Lỗi tạo Edge: {res.error_msg()}")
    print("Đã tạo xong 7 loại Edge quan hệ pháp luật")

    session.release()
    pool.close()
    print("KHỞI TẠO HOÀN TẤT SCHEMA TRÊN NEBULAGRAPH")

if __name__ == "__main__":
    init_schema()