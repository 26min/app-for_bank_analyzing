import logging

# from datetime import datetime
from typing import List

import pandas as pd

from src.utils import get_currency_rates, get_stock_prices, parse_date

logger = logging.getLogger(__name__)


def generate_main_page_data(
    transactions: List[dict], date_time_str: str, settings: dict
) -> dict:
    """Генерирует JSON-данные для Главной страницы согласно критериям примера структуры."""
    target_datetime = parse_date(date_time_str)

    h = target_datetime.hour
    if 6 <= h < 12:
        greeting = "Доброе утро"
    elif 12 <= h < 18:
        greeting = "Добрый день"
    elif 18 <= h < 23:
        greeting = "Добрый вечер"
    else:
        greeting = "Доброй ночи"

    start_of_month = target_datetime.replace(
        day=1, hour=0, minute=0, second=0, microsecond=0
    )
    filtered_tx = [
        t
        for t in transactions
        if start_of_month <= parse_date(t.get("Дата операции")) <= target_datetime
    ]

    cards_spent: dict[str, float] = {}
    for tx in filtered_tx:
        card = str(tx.get("Номер карты", "")).strip()
        amt = float(tx.get("Сумма платежа", 0))
        if card and not pd.isna(tx.get("Номер карты")) and amt < 0:
            cards_spent[card] = cards_spent.get(card, 0.0) + abs(amt)

    cards_json = []
    for c, s in cards_spent.items():
        cards_json.append(
            {
                "last_digits": c,
                "total_spent": round(s, 2),
                "cashback": round(s * 0.01, 2),
            }
        )

    if not cards_json:
        cards_json.append({"last_digits": "0000", "total_spent": 0.0, "cashback": 0.0})

    sorted_tx = sorted(
        filtered_tx, key=lambda x: abs(float(x.get("Сумма платежа", 0))), reverse=True
    )[:5]
    top_5 = [
        {
            "date": parse_date(t.get("Дата операции")).strftime("%d.%m.%Y"),
            "amount": round(float(t.get("Сумма платежа", 0)), 2),
            "category": str(t.get("Категория", "Без категории")),
            "description": str(t.get("Описание", "")),
        }
        for t in sorted_tx
    ]

    return {
        "greeting": greeting,
        "cards": cards_json,
        "top_transactions": top_5,
        "currency_rates": get_currency_rates(
            settings.get("user_currencies", ["RUB", "USD", "EUR", "CNY"])
        ),
        "stock_prices": get_stock_prices(
            settings.get("user_stocks", ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"])
        ),
    }
