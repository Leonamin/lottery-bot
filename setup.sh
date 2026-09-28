#!/usr/bin/env bash
set -euo pipefail

# ============================================================================
# setup.sh – Lottery Bot VPS 1회 설치 스크립트 (uv 기반)
# 사용법: bash setup.sh
# ============================================================================

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$REPO_DIR/venv"
LOG_DIR="$REPO_DIR/logs"

echo "========================================"
echo "  Lottery Bot – VPS Setup (uv)"
echo "========================================"

# 1. Python 버전 확인 (>= 3.9)
echo ""
echo "[1/5] Python 버전 확인..."
PYTHON=""
for candidate in python3 python; do
    if command -v "$candidate" &>/dev/null; then
        ver=$("$candidate" --version 2>&1 | grep -oP '\d+\.\d+')
        major="${ver%.*}"
        minor="${ver#*.}"
        if [ "$major" -ge 3 ] && [ "$minor" -ge 9 ]; then
            PYTHON="$candidate"
            break
        fi
    fi
done

if [ -z "$PYTHON" ]; then
    echo "[ERROR] Python 3.9 이상이 필요합니다. 설치 후 다시 시도해주세요."
    echo "  Ubuntu/Debian: sudo apt install python3"
    exit 1
fi
echo "  ✓ $($PYTHON --version)"

# 2. uv 가상환경 생성
echo ""
echo "[2/5] Python 가상환경 생성 (uv) ..."
if [ -d "$VENV_DIR" ]; then
    echo "  → 기존 venv 발견. 업데이트합니다."
    # uv venv는 --clear로 새로 만들거나, exist_ok로 덮어씀
    uv venv --clear "$VENV_DIR" --python "$PYTHON" -q
    echo "  ✓ venv 재생성 완료"
else
    uv venv "$VENV_DIR" --python "$PYTHON" -q
    echo "  ✓ venv 생성 완료"
fi

# 3. uv로 의존성 설치
echo ""
echo "[3/5] 의존성 패키지 설치 (uv) ..."
uv pip install --python "$VENV_DIR/bin/python" -r "$REPO_DIR/requirements.txt" -q
echo "  ✓ 설치 완료"

# 4. .env 파일 생성 (없는 경우에만)
echo ""
echo "[4/5] 환경 설정 파일 확인..."
if [ -f "$REPO_DIR/.env" ]; then
    echo "  → .env 파일이 이미 존재합니다. 필요시 수동으로 편집하세요."
    echo "    nano $REPO_DIR/.env"
else
    cp "$REPO_DIR/.env.sample" "$REPO_DIR/.env"
    echo "  → .env.sample 로부터 .env 파일을 생성했습니다."
    echo "  ! 반드시 편집하여 실제 계정 정보를 입력하세요:"
    echo "    nano $REPO_DIR/.env"
fi

# 5. 로그 디렉토리 생성
echo ""
echo "[5/5] 로그 디렉토리 생성..."
mkdir -p "$LOG_DIR"
echo "  ✓ $LOG_DIR"

echo ""
echo "========================================"
echo "  설치 완료!"
echo "========================================"
echo ""
echo "다음 단계:"
echo "  1) .env 파일 편집:  nano $REPO_DIR/.env"
echo "  2) 수동 테스트:      cd $REPO_DIR && source venv/bin/activate && python3 controller.py check"
echo "  3) cron 등록:        bash services/install-cron.sh"
echo ""
echo "자세한 내용은 services/VPS_GUIDE.md 를 참고하세요."
