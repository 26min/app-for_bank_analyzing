import json
from unittest.mock import MagicMock, patch

# import pytest

from src.utils import (
    get_currency_rates,
    get_stock_prices,
    load_user_settings,
    parse_date,
)


def test_utils_settings_and_dates(tmp_path):
    """Тестирует чтение файлов конфигурации и парсинг всех форматов дат."""
    # 1. Успешное чтение
    test_file = tmp_path / "user_settings.json"
    test_file.write_text(json.dumps({"user_currencies": ["USD"]}))
    assert load_user_settings(str(test_file))["user_currencies"] == ["USD"]

    # 2. Обработка ошибок файловой системы
    assert "RUB" in load_user_settings("non_existent_file.json")["user_currencies"]
    assert "CNY" in load_user_settings(filepath=["invalid_type"])["user_currencies"]

    # 3. Парсинг форматов дат
    from datetime import datetime

    dt_obj = datetime(2021, 12, 31, 16, 44, 0)
    assert parse_date(dt_obj) == dt_obj
    assert parse_date("2021-12-31 16:44:00").year == 2021
    assert parse_date("31.12.2021").year == 2021
    assert isinstance(parse_date("invalid_date_format"), datetime)


@patch("requests.get")
def test_utils_currency_api_logic(mock_get):
    """Тестирует успешные кросс-курсы валют и перехват сбоев API."""
    # Успешный ответ API
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {"rates": {"RUB": 75.0, "EUR": 0.85, "CNY": 6.5}}
    mock_get.return_value = mock_resp

    res = get_currency_rates(["RUB", "USD", "EUR", "CNY", "UNKNOWN"])
    assert len(res) == 5

    # API выдал ошибку (код 500)
    mock_resp_err = MagicMock()
    mock_resp_err.status_code = 500
    mock_get.return_value = mock_resp_err
    assert len(get_currency_rates(["RUB", "USD"])) == 2


@patch("requests.get")
def test_utils_stock_api_logic(mock_get):
    """Тестирует успешное получение котировок акций и перехват ошибок JSON."""
    # Успешный ответ биржи Yahoo Finance
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "chart": {"result": [{"meta": {"regularMarketPrice": 150.0}}]}
    }
    mock_get.return_value = mock_resp
    assert get_stock_prices(["AAPL"])[0]["price"] == 150.0

    # API выдал пустую структуру или ошибку
    mock_resp_bad = MagicMock()
    mock_resp_bad.status_code = 200
    mock_resp_bad.json.return_value = {"chart": {"result": []}}
    mock_get.return_value = mock_resp_bad
    assert get_stock_prices(["AAPL"])[0]["price"] == 100.0
