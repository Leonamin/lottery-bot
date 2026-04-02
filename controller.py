import os
import sys
from dataclasses import dataclass
from typing import Optional
from dotenv import load_dotenv

import auth
import lotto645
import win720
import notification
import time


@dataclass(frozen=True)
class PurchaseConfig:
    enable_lotto645: bool
    enable_win720: bool
    lotto645_count: int
    win720_count: int


def _normalize_env(name: str) -> Optional[str]:
    value = os.environ.get(name)
    if value is None:
        return None

    value = value.strip()
    if not value or value.startswith("YOUR_"):
        return None

    return value


def _get_notification_target() -> Optional[dict]:
    slack_webhook_url = _normalize_env('SLACK_WEBHOOK_URL')
    discord_webhook_url = _normalize_env('DISCORD_WEBHOOK_URL')
    telegram_bot_token = _normalize_env('TELEGRAM_BOT_TOKEN')
    telegram_chat_id = _normalize_env('TELEGRAM_CHAT_ID')

    if slack_webhook_url:
        return {
            "provider": "slack",
            "webhook_url": slack_webhook_url,
        }

    if discord_webhook_url:
        return {
            "provider": "discord",
            "webhook_url": discord_webhook_url,
        }

    if telegram_bot_token and telegram_chat_id:
        return {
            "provider": "telegram",
            "bot_token": telegram_bot_token,
            "chat_id": telegram_chat_id,
        }

    if telegram_bot_token and not telegram_chat_id:
        print("[Info] TELEGRAM_BOT_TOKEN is set, but TELEGRAM_CHAT_ID is missing. Notifications will be skipped.")

    return None


def _parse_bool_env(name: str, default: bool) -> bool:
    value = _normalize_env(name)
    if value is None:
        return default

    normalized = value.lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False

    raise ValueError(f"Invalid boolean value for {name}: {value}")


def _parse_count_env(name: str, default: int, fallback_name: Optional[str] = None) -> int:
    value = _normalize_env(name)
    source_name = name

    if value is None and fallback_name:
        value = _normalize_env(fallback_name)
        source_name = fallback_name

    if value is None:
        return default

    try:
        count = int(value)
    except ValueError as exc:
        raise ValueError(f"Invalid integer value for {source_name}: {value}") from exc

    if not 1 <= count <= 5:
        raise ValueError(f"{source_name} must be between 1 and 5: {count}")

    return count


def _load_purchase_config() -> PurchaseConfig:
    load_dotenv(override=True)
    return PurchaseConfig(
        enable_lotto645=_parse_bool_env("ENABLE_LOTTO645", True),
        enable_win720=_parse_bool_env("ENABLE_WIN720", False),
        lotto645_count=_parse_count_env("LOTTO645_COUNT", default=5, fallback_name="COUNT"),
        win720_count=_parse_count_env("WIN720_COUNT", default=5),
    )


def _setup_and_login():
    load_dotenv(override=True)
    username = os.environ.get('USERNAME')
    password = os.environ.get('PASSWORD')
    notification_target = _get_notification_target()

    auth_ctrl = auth.AuthController()
    auth_ctrl.login(username, password)

    return auth_ctrl, username, notification_target

def buy_lotto645(authCtrl: auth.AuthController, cnt: int, mode: str):
    lotto = lotto645.Lotto645()
    _mode = lotto645.Lotto645Mode[mode.upper()]
    response = lotto.buy_lotto645(authCtrl, cnt, _mode)
    response['balance'] = authCtrl.get_user_balance()
    return response

def check_winning_lotto645(authCtrl: auth.AuthController) -> dict:
    lotto = lotto645.Lotto645()
    item = lotto.check_winning(authCtrl)
    item['balance'] = authCtrl.get_user_balance()
    return item

def buy_win720(authCtrl: auth.AuthController, username: str, cnt: int):
    pension = win720.Win720()
    response = pension.buy_Win720(authCtrl, username, cnt)
    response['balance'] = authCtrl.get_user_balance()
    return response

def check_winning_win720(authCtrl: auth.AuthController) -> dict:
    pension = win720.Win720()
    item = pension.check_winning(authCtrl)
    item['balance'] = authCtrl.get_user_balance()
    return item

def send_message(mode: int, lottery_type: int, response: dict, notification_target: Optional[dict]):
    notify = notification.Notification()

    if mode == 0:
        if lottery_type == 0:
            notify.send_lotto_winning_message(response, notification_target)
        else:
            notify.send_win720_winning_message(response, notification_target)
    elif mode == 1: 
        if lottery_type == 0:
            notify.send_lotto_buying_message(response, notification_target)
        else:
            notify.send_win720_buying_message(response, notification_target)

def check():
    config = _load_purchase_config()
    if not config.enable_lotto645 and not config.enable_win720:
        print("[Info] All winning checks are disabled. Skipping.")
        return

    auth_ctrl, _, notification_target = _setup_and_login()

    if config.enable_lotto645:
        response = check_winning_lotto645(auth_ctrl)
        send_message(0, 0, response=response, notification_target=notification_target)

    if config.enable_lotto645 and config.enable_win720:
        time.sleep(10)

    if config.enable_win720:
        response = check_winning_win720(auth_ctrl)
        send_message(0, 1, response=response, notification_target=notification_target)

def buy(): 
    load_dotenv(override=True) 
    config = _load_purchase_config()
    mode = "AUTO"

    if not config.enable_lotto645 and not config.enable_win720:
        print("[Info] All lottery purchases are disabled. Skipping.")
        return

    auth_ctrl = None
    username = None
    notification_target = None

    if config.enable_lotto645:
        auth_ctrl, username, notification_target = _setup_and_login()

        response = buy_lotto645(auth_ctrl, config.lotto645_count, mode) 
        send_message(1, 0, response=response, notification_target=notification_target)

    if config.enable_win720:
        if auth_ctrl is not None:
            time.sleep(10)
            auth_ctrl.http_client.session.cookies.clear()

        auth_ctrl, username, notification_target = _setup_and_login()

        response = buy_win720(auth_ctrl, username, config.win720_count) 
        send_message(1, 1, response=response, notification_target=notification_target)

def lotto_buy():
    config = _load_purchase_config()
    auth_ctrl, _, notification_target = _setup_and_login()
    mode = "AUTO"
    
    response = buy_lotto645(auth_ctrl, config.lotto645_count, mode)
    send_message(1, 0, response=response, notification_target=notification_target)

def win720_buy():
    config = _load_purchase_config()
    auth_ctrl, username, notification_target = _setup_and_login()

    response = buy_win720(auth_ctrl, username, config.win720_count)
    send_message(1, 1, response=response, notification_target=notification_target)

def lotto_check():
    auth_ctrl, _, notification_target = _setup_and_login()

    response = check_winning_lotto645(auth_ctrl)
    send_message(0, 0, response=response, notification_target=notification_target)

def win720_check():
    auth_ctrl, _, notification_target = _setup_and_login()

    response = check_winning_win720(auth_ctrl)
    send_message(0, 1, response=response, notification_target=notification_target)

def run():
    if len(sys.argv) < 2:
        print("Usage: python controller.py [buy|check]")
        return

    if sys.argv[1] == "buy":
        buy()
    elif sys.argv[1] == "check":
        check()
    elif sys.argv[1] == "buy_lotto":
        lotto_buy()
    elif sys.argv[1] == "buy_win720":
        win720_buy()
    elif sys.argv[1] == "check_lotto":
        lotto_check()
    elif sys.argv[1] == "check_win720":
        win720_check()
  

if __name__ == "__main__":
    run()
