import os
import sys
from typing import Optional
from dotenv import load_dotenv

import auth
import lotto645
import win720
import notification
import time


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

def buy_win720(authCtrl: auth.AuthController, username: str):
    pension = win720.Win720()
    response = pension.buy_Win720(authCtrl, username)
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
    auth_ctrl, _, notification_target = _setup_and_login()

    response = check_winning_lotto645(auth_ctrl)
    send_message(0, 0, response=response, notification_target=notification_target)

    time.sleep(10)
    
    response = check_winning_win720(auth_ctrl)
    send_message(0, 1, response=response, notification_target=notification_target)

def buy(): 
    load_dotenv(override=True) 
    count = int(os.environ.get('COUNT'))
    mode = "AUTO"

    auth_ctrl, username, notification_target = _setup_and_login()

    response = buy_lotto645(auth_ctrl, count, mode) 
    send_message(1, 0, response=response, notification_target=notification_target)

    time.sleep(10)

    auth_ctrl.http_client.session.cookies.clear()
    auth_ctrl, username, notification_target = _setup_and_login()

    response = buy_win720(auth_ctrl, username) 
    send_message(1, 1, response=response, notification_target=notification_target)

def lotto_buy():
    load_dotenv(override=True)
    count = int(os.environ.get('COUNT'))
    auth_ctrl, _, notification_target = _setup_and_login()
    mode = "AUTO"
    
    response = buy_lotto645(auth_ctrl, count, mode)
    send_message(1, 0, response=response, notification_target=notification_target)

def win720_buy():
    auth_ctrl, username, notification_target = _setup_and_login()

    response = buy_win720(auth_ctrl, username)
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
