import datetime
from datetime import timedelta
from zoneinfo import ZoneInfo

KST = ZoneInfo("Asia/Seoul")
LOTTO645_DRAW_TIME = datetime.time(hour=20, minute=35)
WIN720_DRAW_TIME = datetime.time(hour=19, minute=5)

def get_search_date_range() -> dict:
    today = datetime.datetime.now(tz=KST)
    today_str = today.strftime("%Y%m%d")
    weekago = today - timedelta(days=7)
    weekago_str = weekago.strftime("%Y%m%d")
    return {
        "searchStartDate": weekago_str,
        "searchEndDate": today_str
    }


def now_kst() -> datetime.datetime:
    return datetime.datetime.now(tz=KST)


def parse_draw_date(value: str):
    if not isinstance(value, str):
        return None

    value = value.strip()
    if not value or value == "-":
        return None

    for fmt in ("%Y-%m-%d", "%Y%m%d", "%Y.%m.%d"):
        try:
            return datetime.datetime.strptime(value, fmt).date()
        except ValueError:
            continue

    return None


def is_draw_pending(lottery_type: str, draw_date_value: str):
    draw_date = parse_draw_date(draw_date_value)
    if draw_date is None:
        return None

    if lottery_type == "lotto645":
        draw_time = LOTTO645_DRAW_TIME
    elif lottery_type == "win720":
        draw_time = WIN720_DRAW_TIME
    else:
        return None

    draw_datetime = datetime.datetime.combine(draw_date, draw_time, tzinfo=KST)
    return now_kst() < draw_datetime

SLOTS = ["A", "B", "C", "D", "E"]
