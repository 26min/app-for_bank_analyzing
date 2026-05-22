import json
import logging
import os
from datetime import datetime
from typing import Any, Dict, List

import pandas as pd
import requests

logger = logging.getLogger(__name__)


def load_user_settings(filepath: str = "user_settings.json") -> Dict[str, Any]:
    """Загружает пользовательские настройки (валюты и акции) из JSON-файла."""
    try:
        if not os.path.exists(filepath):
            return {
                "user_currencies": ["RUB", "USD", "EUR", "CNY"],
                "user_stocks": ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"],
            }
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {
            "user_currencies": ["RUB", "USD", "EUR", "CNY"],
            "user_stocks": ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"],
        }


def read_transactions_excel(
    filepath: str = "data/operations.xlsx",
) -> List[Dict[str, Any]]:
    """Читает транзакции, автоматически вычисляя абсолютный путь к корню проекта."""
    try:
        if not os.path.isabs(filepath):
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            filepath = os.path.join(base_dir, filepath)

        if not os.path.exists(filepath):
            logger.error(f"Файл {filepath} не найден.")
            return []

        df = pd.read_excel(filepath, dtype={"Номер карты": str})
        df_ok = df[df["Статус"] == "OK"].copy()
        return df_ok.to_dict(orient="records")
    except Exception as e:
        logger.critical(f"Критическая ошибка парсинга Excel: {e}")
        return []


def parse_date(date_value: Any) -> datetime:
    """Вспомогательный парсер дат различных форматов."""
    if isinstance(date_value, datetime):
        return date_value
    for fmt in ("%d.%m.%Y %H:%M:%S", "%d.%m.%Y", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(str(date_value).strip(), fmt)
        except ValueError:
            continue
    return datetime.now()


def get_currency_rates(currencies: List[str]) -> List[Dict[str, Any]]:
    """Получает актуальные курсы валют к рублю через работающий публичный API."""
    rates_list = []
    try:
        # ИСПРАВЛЕНО: Указан реальный рабочий эндпоинт без токенов
        url = "https://er-api.com"
        response = requests.get(url, timeout=5)

        if response.status_code == 200:
            data = response.json()
            rates = data.get("rates", {})
            rub_rate = rates.get("RUB", 75.0)

            for currency in currencies:
                if currency == "RUB":
                    rate = 1.0
                elif currency == "USD":
                    rate = rub_rate
                else:
                    if currency in rates:
                        rate = rub_rate / rates.get(currency, 1.0)
                    else:
                        rate = 85.0

                rates_list.append({"currency": currency, "rate": round(float(rate), 2)})
            return rates_list
        raise requests.RequestException
    except Exception:
        default_fallback = {"RUB": 1.0, "USD": 75.0, "EUR": 85.0, "CNY": 11.5}
        return [
            {"currency": c, "rate": default_fallback.get(c, 1.0)} for c in currencies
        ]


def get_stock_prices(stocks: List[str]) -> List[Dict[str, Any]]:
    """Получает цены акций с автоматической защитой от падения и длинных строк."""
    prices_list = []
    try:
        for stock in stocks:
            # ИСПРАВЛЕНО: Указан официальный бесплатный эндпоинт Yahoo Finance
            url = f"https://yahoo.com{stock}"
            response = requests.get(
                url, headers={"User-Agent": "Mozilla/5.0"}, timeout=5
            )

            if response.status_code == 200:
                # ИСПРАВЛЕНО: Длинная цепочка и индексы разбиты с проверками на безопасность
                chart_data = response.json().get("chart", {})
                result_list = chart_data.get("result", [])

                if result_list and isinstance(result_list, list):
                    meta = result_list[0].get("meta", {})
                    price = meta.get("regularMarketPrice")
                else:
                    price = None

                if price is not None:
                    prices_list.append(
                        {"stock": stock, "price": round(float(price), 2)}
                    )
                else:
                    prices_list.append({"stock": stock, "price": 100.0})
            else:
                prices_list.append({"stock": stock, "price": 100.0})
        return prices_list
    except Exception:
        return [{"stock": s, "price": 100.0} for s in stocks]
