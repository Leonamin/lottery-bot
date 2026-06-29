# Lottery Bot – VPS 배포 가이드

> GitHub Workflow 대신 **VPS (Virtual Private Server)** 에서 로또 구매 봇을 실행하기 위한 가이드입니다.
> Workflow의 4주 자동 중단 문제와 시간 드리프트 문제를 해결합니다.

---

## 📋 상태 / Status

| 항목 | 상태 |
|---|---|
| **마이그레이션 일자** | `YYYY-MM-DD` (여기에 날짜를 기록하세요) |
| **서버 호스트** | (서버명/IP) |
| **서버 OS** | (예: Ubuntu 22.04 LTS) |
| **Python 버전** | (예: 3.10.12) |
| **설치 완료** | ✅ / ❌ |
| **cron 등록** | ✅ / ❌ |
| **최초 구매 테스트** | ✅ / ❌ |
| **알림 테스트** | ✅ / ❌ |
| **정상 운영 시작일** | `YYYY-MM-DD` |

---

## 1. 전제 조건 (Prerequisites)

- **Linux VPS** (Ubuntu 22.04 LTS 권장, CentOS/RHEL/Debian 가능)
- **Python 3.9 이상**
- **git**
- **cron** (대부분의 리눅스에 기본 내장)

### 1.1 시스템 패키지 설치

```bash
# Ubuntu / Debian
sudo apt update
sudo apt install python3 python3-venv python3-pip git -y

# CentOS / RHEL / Rocky
sudo yum install python3 python3-pip git -y
```

### 1.2 시간대 확인 (KST)

```bash
timedatectl
# Local time: Asia/Seoul (KST, +0900) 이어야 함

# 만약 아니라면:
sudo timedatectl set-timezone Asia/Seoul
```

> **NTP 자동 동기화**가 활성화되어 있는지 확인하세요. cron의 정확한 실행 시간 보장에 필수입니다.

---

## 2. 설치 (Setup)

### 2.1 저장소 클론

```bash
mkdir -p ~/services && cd ~/services
git clone <저장소-URL> lottery-bot
cd lottery-bot
```

### 2.2 설치 스크립트 실행

```bash
bash setup.sh
```

`setup.sh`는 다음 작업을 자동으로 수행합니다:

1. Python 3.9+ 버전 확인
2. 가상환경(`venv/`) 생성
3. pip 업그레이드 + `requirements.txt` 의존성 설치
4. `.env` 파일 생성 (없는 경우 `.env.sample` 복사)
5. `logs/` 디렉토리 생성

### 2.3 환경 변수 설정

`.env` 파일을 편집하여 동행복권 계정과 알림 정보를 입력하세요.

```bash
nano .env
```

필수 항목:

| 변수 | 설명 | 예시 |
|---|---|---|
| `USERNAME` | 동행복권 아이디 | `myid123` |
| `PASSWORD` | 동행복권 비밀번호 | `mypassword!` |
| `ENABLE_LOTTO645` | 로또 6/45 구매 활성화 | `true` |
| `LOTTO645_COUNT` | 구매할 로또 회당 개수 (1-5) | `5` |

선택 항목:

| 변수 | 설명 | 예시 |
|---|---|---|
| `ENABLE_WIN720` | 연금복권 720 구매 활성화 | `false` |
| `WIN720_COUNT` | 연금복권 구매 개수 (1-5) | `5` |
| `SLACK_WEBHOOK_URL` | Slack 알림 URL | `https://hooks.slack.com/...` |
| `DISCORD_WEBHOOK_URL` | Discord 알림 URL | `https://discord.com/api/webhooks/...` |
| `TELEGRAM_BOT_TOKEN` | 텔레그램 봇 토큰 | `123456:ABC-DEF1234` |
| `TELEGRAM_CHAT_ID` | 텔레그램 채팅 ID | `123456789` |

### 2.4 수동 테스트

실제로 정상 동작하는지 미리 확인합니다.

```bash
# 가상환경 활성화
source venv/bin/activate

# 당첨 내역 조회 테스트 (로그인 + 조회)
python3 controller.py check

# 로또 구매 테스트 (실제 구매됨 — 주의!)
# python3 controller.py buy_lotto
```

---

## 3. 스케줄링 (Cron)

VPS에서는 **cron**을 사용하여 GitHub Workflow와 동일한 일정으로 작업을 실행합니다.

### 3.1 cron 설치 (자동)

```bash
bash install-cron.sh
```

위 스크립트는 다음 cron 작업을 등록합니다:

| 작업 | 일정 (KST) | 설명 |
|---|---|---|
| **로또 구매** (`controller.py buy`) | 매주 **월요일 19:00** | 토요일 추첨 전 구매 |
| **당첨 확인** (`controller.py check`) | 매주 **토요일 22:00** | 20:35 추첨 후 결과 확인 |

### 3.2 수동 등록

직접 crontab을 편집하려면:

```bash
crontab -e
```

다음 내용을 추가합니다:

```cron
# Lottery Bot - Buy (every Monday 19:00 KST)
TZ=Asia/Seoul
0 19 * * 1 cd /home/USER/lottery-bot && /home/USER/lottery-bot/venv/bin/python3 controller.py buy >> /home/USER/lottery-bot/logs/buy.log 2>&1

# Lottery Bot - Check winning (every Saturday 22:00 KST)
0 22 * * 6 cd /home/USER/lottery-bot && /home/USER/lottery-bot/venv/bin/python3 controller.py check >> /home/USER/lottery-bot/logs/check.log 2>&1
```

> `TZ=Asia/Seoul` 라인이 crontab 최상단에 있어야 **KST 기준**으로 동작합니다.
> `venv/bin/python3`로 직접 실행해야 가상환경 패키지가 로드됩니다.

### 3.3 cron 확인

```bash
crontab -l
```

출력 예시:

```
TZ=Asia/Seoul
# Lottery Bot - Buy (every Monday 19:00 KST)
0 19 * * 1 cd /home/user/services/lottery-bot && /home/user/services/lottery-bot/venv/bin/python3 controller.py buy >> /home/user/services/lottery-bot/logs/buy.log 2>&1

# Lottery Bot - Check winning (every Saturday 22:00 KST)
0 22 * * 6 cd /home/user/services/lottery-bot && /home/user/services/lottery-bot/venv/bin/python3 controller.py check >> /home/user/services/lottery-bot/logs/check.log 2>&1
```

---

## 4. 로그 확인 (Monitoring)

### 4.1 로그 파일

```bash
# 구매 로그
tail -f ~/services/lottery-bot/logs/buy.log

# 당첨 확인 로그
tail -f ~/services/lottery-bot/logs/check.log

# 최근 50줄
tail -50 ~/services/lottery-bot/logs/buy.log
```

### 4.2 cron 실행 기록 확인

```bash
# cron 로그 (Ubuntu)
grep -i "controller.py" /var/log/syslog | tail -20

# cron 로그 (CentOS/RHEL)
grep -i "controller.py" /var/log/cron | tail -20
```

### 4.3 다음 실행 시간 확인

```bash
# 다음 cron 실행 시간을 사람이 읽기 쉽게 표시
echo "다음 구매: Mon 19:00 KST | 다음 당첨 확인: Sat 22:00 KST"

# 실제 cron 데몬 상태
systemctl status cron
```

---

## 5. 업데이트 (Updating)

코드가 업데이트되었을 때:

```bash
cd ~/services/lottery-bot
git pull
source venv/bin/activate
pip install -r requirements.txt -q
```

> 보통 의존성 변경만 있으면 `pip install`만 하면 됩니다. 가상환경을 다시 생성할 필요는 없습니다.

---

## 6. 문제 해결 (Troubleshooting)

### 6.1 로그인 실패

```bash
# .env 파일 확인
cat ~/services/lottery-bot/.env | grep -E "USERNAME|PASSWORD"

# 직접 테스트
cd ~/services/lottery-bot && source venv/bin/activate && python3 controller.py check
```

### 6.2 구매 실패

- **"Not enough balance"** → 계좌에 예치금 충전 필요
- **"Already purchased"** → 해당 회차 이미 구매 완료
- **"Login required"** → 세션 만료, 자동 재로그인 시도

### 6.3 cron이 실행되지 않음

```bash
# cron 데몬 상태 확인
systemctl status cron
sudo systemctl restart cron

# crontab 문법 확인
crontab -l

# 로그 확인
grep -i "controller" /var/log/syslog | tail -10
```

### 6.4 시간대 문제

```bash
# 시스템 시간대 확인
timedatectl

# crontab에 TZ 라인이 있는지 확인
crontab -l | head -5
```

---

## 7. GitHub Workflow vs VPS 비교

| 항목 | GitHub Workflow | VPS (cron) |
|---|---|---|
| **실행 제한** | 60일 무활동 시 비활성화 | 제한 없음 |
| **시간 정확도** | UTC cron + 지연 가능 | KST 직접 지정, 정확 |
| **설정 난이도** | 쉬움 (Fork + Secrets) | 중간 (서버 셋업 필요) |
| **비용** | 무료 (공개 저장소) | 서버 비용 발생 |
| **로그 확인** | GitHub UI | `tail -f` 또는 journalctl |
| **알림** | Slack/Discord/Telegram | 동일 (동일한 notification.py) |
| **업데이트** | Pull Request + Merge | `git pull` |
| **모니터링** | GitHub Actions 탭 | 서버 SSH 접속 |

---

## 8. 부록: systemd timer 사용하기 (고급)

cron 대신 systemd timer를 사용할 수도 있습니다. 더 정교한 로깅과 `Persistent=true` 옵션(서버 종료 시 missed job 실행)을 제공합니다.

### 서비스 파일: `~/.config/systemd/user/lotto-buy.service`

```ini
[Unit]
Description=Lottery Bot - Buy Lotto Tickets

[Service]
Type=oneshot
ExecStart=%h/lottery-bot/venv/bin/python3 %h/lottery-bot/controller.py buy
WorkingDirectory=%h/lottery-bot
Environment=TZ=Asia/Seoul

[Install]
WantedBy=default.target
```

### 타이머 파일: `~/.config/systemd/user/lotto-buy.timer`

```ini
[Unit]
Description=Lottery Bot Buy Timer

[Timer]
OnCalendar=Mon *-*-* 19:00:00 Asia/Seoul
Persistent=true

[Install]
WantedBy=timers.target
```

활성화:

```bash
systemctl --user daemon-reload
systemctl --user enable --now lotto-buy.timer
systemctl --user enable --now lotto-check.timer
systemctl --user list-timers
```

---

## 9. 부록: 운영 체크리스트

- [ ] 계정에 예치금 충분한지 확인
- [ ] 로그가 정상적으로 쌓이는지 확인
- [ ] 구매 후 알림이 오는지 확인
- [ ] 당첨 확인 후 알림이 오는지 확인
- [ ] 매주 월요일 구매 실행 여부 확인
- [ ] 서버 시간대 / NTP 동기화 확인

---

> 이 문서는 `services/VPS_GUIDE.md`에 위치합니다.
> 배포 상태는 상단 **Status** 표를 업데이트하여 추적하세요.
