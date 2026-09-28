#!/usr/bin/env bash
set -euo pipefail

# ============================================================================
# install-cron.sh – Lottery Bot cron 작업 등록 스크립트
# 사용법: bash services/install-cron.sh
# ============================================================================

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_PYTHON="$REPO_DIR/venv/bin/python3"
CRON_CMD_BUY="cd $REPO_DIR && $VENV_PYTHON controller.py buy >> $REPO_DIR/logs/buy.log 2>&1"
CRON_CMD_CHECK="cd $REPO_DIR && $VENV_PYTHON controller.py check >> $REPO_DIR/logs/check.log 2>&1"

# 크론탭 라인 (KST 기준)
#  로또 구매:   매주 월요일 10:00 UTC (= 19:00 KST)
#  당첨 확인:  매주 토요일 13:00 UTC (= 22:00 KST)
CRON_BUY="0 10 * * 1 $CRON_CMD_BUY"
CRON_CHECK="0 13 * * 6 $CRON_CMD_CHECK"

echo "========================================"
echo "  Lottery Bot – Cron 설치"
echo "========================================"
echo ""
echo "등록할 작업:"
echo "  1) 로또 구매  → 매주 월요일 10:00 UTC (19:00 KST)"
echo "     $CRON_BUY"
echo "  2) 당첨 확인  → 매주 토요일 13:00 UTC (22:00 KST)"
echo "     $CRON_CHECK"
echo ""

# 필수 확인
if [ ! -f "$VENV_PYTHON" ]; then
    echo "[ERROR] 가상환경을 찾을 수 없습니다: $VENV_PYTHON"
    echo "  먼저 setup.sh 를 실행해주세요."
    exit 1
fi

if [ ! -f "$REPO_DIR/.env" ]; then
    echo "[WARN] .env 파일이 없습니다. 먼저 설정 후 cron을 등록하세요."
    echo "  cp $REPO_DIR/.env.sample $REPO_DIR/.env"
    echo "  nano $REPO_DIR/.env"
fi

echo ""
echo "계속하시겠습니까? (y/N)"
read -r confirm
if [ "$confirm" != "y" ] && [ "$confirm" != "Y" ]; then
    echo "취소했습니다."
    exit 0
fi

# 임시 파일에 기존 크론 + 새 라인을 작성
TMP_CRON=$(mktemp)
crontab -l 2>/dev/null | grep -v "controller.py" > "$TMP_CRON" || true

{
    echo ""
    echo "# Lottery Bot - Buy (every Monday 10:00 UTC = 19:00 KST)"
    echo "$CRON_BUY"
    echo ""
    echo "# Lottery Bot - Check winning (every Saturday 13:00 UTC = 22:00 KST)"
    echo "$CRON_CHECK"
} >> "$TMP_CRON"

crontab "$TMP_CRON"
rm -f "$TMP_CRON"

echo ""
echo "✓ cron 작업이 등록되었습니다!"
echo ""
echo "확인: crontab -l"
echo ""
echo "로그 확인:"
echo "  tail -f $REPO_DIR/logs/buy.log"
echo "  tail -f $REPO_DIR/logs/check.log"
