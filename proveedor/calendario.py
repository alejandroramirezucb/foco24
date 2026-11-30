from datetime import date, datetime, timedelta, timezone

BOLIVIA = timezone(timedelta(hours=-4))


def miles(numero: int) -> str:
    return f"{numero:,}".replace(",", " ")


def hoy_en_bolivia() -> date:
    return datetime.now(BOLIVIA).date()


def manana_en_bolivia() -> date:
    return hoy_en_bolivia() + timedelta(days=1)
