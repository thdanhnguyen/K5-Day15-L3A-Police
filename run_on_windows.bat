@echo off
setlocal enabledelayedexpansion

echo    KHOI TAO HE THONG DMT LEGAL GRAPHRAG - NEBULAGRAPH 

REM BUOC 1: Kiem tra trong so PhoBERT fine-tune
echo.
echo [BUOC 1] Kiem tra thu muc mo hinh PhoBERT...
if not exist "finetune\saved_model" (
    echo [LOI] Thieu thu muc "finetune\saved_model"!
    echo Vui long tai 'best_model' va 'last_model' tu Google Drive vao finetune\saved_model\
    pause
    exit /b 1
)
if not exist "finetune\checkpoints" mkdir finetune\checkpoints
echo [OK] Da xac nhan thu muc finetune.

REM BUOC 2: Chon che do trien khai (API hoac Local)
echo.
echo [BUOC 2] Chon che do trien khai he thong:
echo   1. Che do API
echo   2. Che do Local 
set "MODE_CHOICE="
set /p MODE_CHOICE="Nhap lua chon cua ban (1 hoac 2, mac dinh 1): "
if "%MODE_CHOICE%"=="" set "MODE_CHOICE=1"

if "%MODE_CHOICE%"=="2" (
    set "DEPLOY_MODE=local"
    echo [INFO] Da chon che do: LOCAL LLM
) else (
    set "DEPLOY_MODE=api"
    echo [INFO] Da chon che do: API CLOUD
)

REM Kiem tra file .env va API Key
if not exist ".env" (
    if exist ".env.example" (
        copy ".env.example" ".env" > nul
        echo [INFO] Da tao file .env tu .env.example
    ) else (
        type nul > .env
        echo [INFO] Da tao file .env moi
    )
)

if "%DEPLOY_MODE%"=="api" (
    echo.
    echo [KIEM TRA KEY] Dang kiem tra API Key trong file .env...
    set "NEED_OPENROUTER=0"
    set "NEED_TYPESAFE=0"

    powershell -NoProfile -Command "$c = Get-Content '.env' -Raw; if ($c -notmatch 'OPENROUTER_API_KEY=\S+' -or $c -match 'your_openrouter_api_key_here') { exit 1 } else { exit 0 }"
    if !errorlevel! neq 0 set "NEED_OPENROUTER=1"

    powershell -NoProfile -Command "$c = Get-Content '.env' -Raw; if ($c -notmatch 'TYPESAFE_API_KEY=\S+' -or $c -match 'your_typesafe_api_key_here') { exit 1 } else { exit 0 }"
    if !errorlevel! neq 0 set "NEED_TYPESAFE=1"

    if "!NEED_OPENROUTER!"=="1" (
        echo [CANH BAO] Chua co OPENROUTER_API_KEY hop le trong file .env!
        set "INPUT_OR_KEY="
        set /p INPUT_OR_KEY="Vui long nhap OPENROUTER_API_KEY (hoac nhan Enter de tu dien sau): "
        if not "!INPUT_OR_KEY!"=="" (
            powershell -NoProfile -Command "$f='.env'; $k=$env:INPUT_OR_KEY; $c=Get-Content $f -Raw; if($c -match '(?m)^OPENROUTER_API_KEY=.*'){$c=$c -replace '(?m)^OPENROUTER_API_KEY=.*','OPENROUTER_API_KEY='+$k}else{$c+=\"`r`nOPENROUTER_API_KEY=$k\"}; Set-Content -Path $f -Value $c -NoNewline"
            echo [OK] Da luu OPENROUTER_API_KEY vao .env
        ) else (
            echo [LUU Y] Hay mo file .env va dien OPENROUTER_API_KEY truoc khi chat.
        )
    ) else (
        echo [OK] Da tim thay OPENROUTER_API_KEY trong .env
    )

    if "!NEED_TYPESAFE!"=="1" (
        echo [CANH BAO] Chua co TYPESAFE_API_KEY hop le trong file .env!
        set "INPUT_TS_KEY="
        set /p INPUT_TS_KEY="Vui long nhap TYPESAFE_API_KEY (hoac nhan Enter de bo qua/dung OpenRouter fallback): "
        if not "!INPUT_TS_KEY!"=="" (
            powershell -NoProfile -Command "$f='.env'; $k=$env:INPUT_TS_KEY; $c=Get-Content $f -Raw; if($c -match '(?m)^TYPESAFE_API_KEY=.*'){$c=$c -replace '(?m)^TYPESAFE_API_KEY=.*','TYPESAFE_API_KEY='+$k}else{$c+=\"`r`nTYPESAFE_API_KEY=$k\"}; Set-Content -Path $f -Value $c -NoNewline"
            echo [OK] Da luu TYPESAFE_API_KEY vao .env
        )
    ) else (
        echo [OK] Da tim thay TYPESAFE_API_KEY trong .env
    )
)

REM BUOC 3: Chon phien ban PyTorch / CUDA
echo.
echo [BUOC 3] Chon phien ban PyTorch / CUDA phu hop voi may cua ban:
echo   1. CUDA 12.1 (cu121 - Khuyen nghi cho RTX 30xx/40xx)
echo   2. CUDA 12.4 (cu124 - Driver NVIDIA moi)
echo   3. CUDA 11.8 (cu118 - Card/Driver cu hon)
echo   4. CPU Only  (cpu   - May khong co GPU NVIDIA)
set "CUDA_CHOICE="
set /p CUDA_CHOICE="Nhap lua chon cua ban (1-4, mac dinh 1): "
if "%CUDA_CHOICE%"=="" set "CUDA_CHOICE=1"

set "COMPOSE_FILES=-f docker-compose.yml"
if "%CUDA_CHOICE%"=="2" (
    set "TORCH_INDEX_URL=https://download.pytorch.org/whl/cu124"
    set "LLAMA_CUDA_TAG=cu124"
) else if "%CUDA_CHOICE%"=="3" (
    set "TORCH_INDEX_URL=https://download.pytorch.org/whl/cu118"
    set "LLAMA_CUDA_TAG=cu118"
) else if "%CUDA_CHOICE%"=="4" (
    set "TORCH_INDEX_URL=https://download.pytorch.org/whl/cpu"
    set "LLAMA_CUDA_TAG=cpu"
    set "COMPOSE_FILES=-f docker-compose.yml -f docker-compose.cpu.yml"
) else (
    set "TORCH_INDEX_URL=https://download.pytorch.org/whl/cu121"
    set "LLAMA_CUDA_TAG=cu121"
)

echo [INFO] Cau hinh Build: DEPLOY_MODE=%DEPLOY_MODE% | TAG=%LLAMA_CUDA_TAG%

REM BUOC 4: Build Docker Image
echo.
echo [BUOC 4] Build Docker Images...
docker compose %COMPOSE_FILES% build --build-arg DEPLOY_MODE=%DEPLOY_MODE% --build-arg TORCH_INDEX_URL=%TORCH_INDEX_URL% --build-arg LLAMA_CUDA_TAG=%LLAMA_CUDA_TAG%
if %errorlevel% neq 0 (
    echo [LOI] Build Docker Image that bai!
    pause
    exit /b %errorlevel%
)

REM BUOC 5: Tai mo hinh can thiet
if "%DEPLOY_MODE%"=="local" (
    echo.
    echo [BUOC 5.1] Tai mo hinh Qwen 14B Local...
    docker compose %COMPOSE_FILES% run --rm api python scripts/download_model_query.py
    if !errorlevel! neq 0 (
        echo [LOI] Tai model Qwen that bai!
        pause
        exit /b !errorlevel!
    )
) else (
    echo.
    echo [BUOC 5.1] Che do API: Bo qua tai mo hinh Qwen 14B Local.
)

echo.
echo [BUOC 5.2] Tai mo hinh Reranker BGE-M3...
docker compose %COMPOSE_FILES% run --rm api python scripts/download_reranker.py
if %errorlevel% neq 0 (
    echo [LOI] Tai Reranker that bai!
    pause
    exit /b %errorlevel%
)

echo.
echo [BUOC 5.3] Tai mo hinh Embedding BGE-M3...
docker compose %COMPOSE_FILES% run --rm api python scripts/download_bge_m3.py
if %errorlevel% neq 0 (
    echo [LOI] Tai BGE-M3 that bai!
    pause
    exit /b %errorlevel%
)

echo.
echo [BUOC 5.4] Tai trong so VietOCR (VGG-Transformer)...
docker compose %COMPOSE_FILES% run --rm api python scripts/download_vietocr.py
if %errorlevel% neq 0 (
    echo [LOI] Tai VietOCR that bai!
    pause
    exit /b %errorlevel%
)

REM BUOC 6: Khoi dong cum dich vu
echo.
echo [BUOC 6] Khoi dong toan bo container dich vu...
docker compose %COMPOSE_FILES% down
docker compose %COMPOSE_FILES% up -d

REM BUOC 7: Doi NebulaGraph va nap Schema
echo.
echo [BUOC 7] Cho cum NebulaGraph dong bo dich vu (30 giay)...
timeout /t 30 /nobreak > nul

echo Nap Schema DDL vao NebulaGraph...
docker compose %COMPOSE_FILES% exec -T api python scripts/init_nebula_schema.py
if %errorlevel% neq 0 (
    echo [LOI] Nap Schema that bai!
    pause
    exit /b %errorlevel%
)

echo.
echo    HE THONG DA SAN SANG! (%DEPLOY_MODE% / %LLAMA_CUDA_TAG%)
echo Giao dien Web UI: http://localhost:8000
echo URL Swagger Docs: http://localhost:8000/docs
echo Elasticsearch:    http://localhost:9200
echo NebulaGraph:      localhost:9669 (Space: legal_graph)
pause
