#!/bin/bash
set -e
echo "   KHOI TAO HE THONG LEGAL GRAPHRAG - NEBULAGRAPH"

# BUOC 1: Kiem tra thu muc PhoBERT
echo ""
echo "[BUOC 1] Kiem tra mo hinh PhoBERT..."
if [ ! -d "finetune/saved_model" ]; then
    echo "[LOI] Thieu thu muc 'finetune/saved_model'!"
    echo "Vui long tai 'best_model' va 'last_model' vao thu muc finetune/saved_model/"
    exit 1
fi
mkdir -p finetune/checkpoints
echo "[OK] Da xac nhan thu muc finetune."

# BUOC 2: Chon che do trien khai (API hoac Local)
echo ""
echo "[BUOC 2] Chon che do trien khai he thong:"
echo "  1. Che do API"
echo "  2. Che do Local"
read -p "Nhap lua chon cua ban (1 hoac 2, mac dinh 1): " MODE_CHOICE
MODE_CHOICE=${MODE_CHOICE:-1}

if [ "$MODE_CHOICE" = "2" ]; then
    DEPLOY_MODE="local"
    echo "[INFO] Da chon che do: LOCAL LLM"
else
    DEPLOY_MODE="api"
    echo "[INFO] Da chon che do: API CLOUD"
fi

# Kiem tra file .env va API Key
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo "[INFO] Da tao file .env tu .env.example"
    else
        touch .env
        echo "[INFO] Da tao file .env moi"
    fi
fi

update_env_key() {
    local key_name="$1"
    local key_val="$2"
    if grep -q "^${key_name}=" .env; then
        sed -i "s|^${key_name}=.*|${key_name}=${key_val}|" .env
    else
        echo "${key_name}=${key_val}" >> .env
    fi
}

if [ "$DEPLOY_MODE" = "api" ]; then
    echo ""
    echo "[KIEM TRA KEY] Dang kiem tra API Key trong file .env..."

    CURRENT_OR=$(grep -E "^OPENROUTER_API_KEY=" .env | cut -d'=' -f2- | tr -d '\r' || true)
    if [ -z "$CURRENT_OR" ] || [ "$CURRENT_OR" = "your_openrouter_api_key_here" ]; then
        echo "[CANH BAO] Chua co OPENROUTER_API_KEY hop le trong file .env!"
        read -p "Vui long nhap OPENROUTER_API_KEY (hoac nhan Enter de tu dien sau): " INPUT_OR
        if [ -n "$INPUT_OR" ]; then
            update_env_key "OPENROUTER_API_KEY" "$INPUT_OR"
            echo "[OK] Da luu OPENROUTER_API_KEY vao .env"
        else
            echo "[LUU Y] Hay mo file .env va dien OPENROUTER_API_KEY truoc khi chat."
        fi
    else
        echo "[OK] Da tim thay OPENROUTER_API_KEY trong .env"
    fi

    CURRENT_TS=$(grep -E "^TYPESAFE_API_KEY=" .env | cut -d'=' -f2- | tr -d '\r' || true)
    if [ -z "$CURRENT_TS" ] || [ "$CURRENT_TS" = "your_typesafe_api_key_here" ]; then
        echo "[CANH BAO] Chua co TYPESAFE_API_KEY hop le trong file .env!"
        read -p "Vui long nhap TYPESAFE_API_KEY (hoac nhan Enter de bo qua/dung OpenRouter fallback): " INPUT_TS
        if [ -n "$INPUT_TS" ]; then
            update_env_key "TYPESAFE_API_KEY" "$INPUT_TS"
            echo "[OK] Da luu TYPESAFE_API_KEY vao .env"
        fi
    else
        echo "[OK] Da tim thay TYPESAFE_API_KEY trong .env"
    fi
fi

# BUOC 3: Chon phien ban PyTorch / CUDA
echo ""
echo "[BUOC 3] Chon phien ban PyTorch / CUDA phu hop voi may cua ban:"
echo "  1. CUDA 12.1 (cu121 - Khuyen nghi cho RTX 30xx/40xx)"
echo "  2. CUDA 12.4 (cu124 - Driver NVIDIA moi)"
echo "  3. CUDA 11.8 (cu118 - Card/Driver cu hon)"
echo "  4. CPU Only  (cpu   - May khong co GPU NVIDIA)"
read -p "Nhap lua chon cua ban (1-4, mac dinh 1): " CUDA_CHOICE
CUDA_CHOICE=${CUDA_CHOICE:-1}

COMPOSE_FILES="-f docker-compose.yml"
case "$CUDA_CHOICE" in
    2)
        TORCH_INDEX_URL="https://download.pytorch.org/whl/cu124"
        LLAMA_CUDA_TAG="cu124"
        ;;
    3)
        TORCH_INDEX_URL="https://download.pytorch.org/whl/cu118"
        LLAMA_CUDA_TAG="cu118"
        ;;
    4)
        TORCH_INDEX_URL="https://download.pytorch.org/whl/cpu"
        LLAMA_CUDA_TAG="cpu"
        COMPOSE_FILES="-f docker-compose.yml -f docker-compose.cpu.yml"
        ;;
    *)
        TORCH_INDEX_URL="https://download.pytorch.org/whl/cu121"
        LLAMA_CUDA_TAG="cu121"
        ;;
esac

echo "[INFO] Cau hinh Build: DEPLOY_MODE=$DEPLOY_MODE | TAG=$LLAMA_CUDA_TAG"

# BUOC 4: Build Image Docker
echo ""
echo "[BUOC 4] Build Docker Images..."
docker compose $COMPOSE_FILES build \
    --build-arg DEPLOY_MODE="$DEPLOY_MODE" \
    --build-arg TORCH_INDEX_URL="$TORCH_INDEX_URL" \
    --build-arg LLAMA_CUDA_TAG="$LLAMA_CUDA_TAG"

# BUOC 5: Tai mo hinh can thiet
if [ "$DEPLOY_MODE" = "local" ]; then
    echo ""
    echo "[BUOC 5.1] Tai mo hinh Qwen 14B Local..."
    docker compose $COMPOSE_FILES run --rm api python scripts/download_model_query.py
else
    echo ""
    echo "[BUOC 5.1] Che do API: Bo qua tai mo hinh Qwen 14B Local."
fi

echo ""
echo "[BUOC 5.2] Tai mo hinh Reranker BGE-M3..."
docker compose $COMPOSE_FILES run --rm api python scripts/download_reranker.py

echo ""
echo "[BUOC 5.3] Tai mo hinh Embedding BGE-M3..."
docker compose $COMPOSE_FILES run --rm api python scripts/download_bge_m3.py

echo ""
echo "[BUOC 5.4] Tai trong so VietOCR (VGG-Transformer)..."
docker compose $COMPOSE_FILES run --rm api python scripts/download_vietocr.py

# BUOC 6: Khoi dong toan bo he thong
echo ""
echo "[BUOC 6] Khoi dong cac container..."
docker compose $COMPOSE_FILES down
docker compose $COMPOSE_FILES up -d

# BUOC 7: Doi NebulaGraph va nap Schema
echo ""
echo "[BUOC 7] Cho cum NebulaGraph dong bo dich vu (30 giay)..."
sleep 30

echo "Nap Schema DDL vao NebulaGraph..."
docker compose $COMPOSE_FILES exec -T api python scripts/init_nebula_schema.py

echo ""
echo "   HE THONG DA SAN SANG! ($DEPLOY_MODE / $LLAMA_CUDA_TAG)"
echo "Giao dien Web UI: http://localhost:8000"
echo "URL Swagger Docs: http://localhost:8000/docs"
echo "Elasticsearch:    http://localhost:9200"
echo "NebulaGraph:      localhost:9669 (Space: legal_graph)"
