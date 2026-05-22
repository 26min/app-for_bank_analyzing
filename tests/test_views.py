# import pytest

from src.views import generate_main_page_data


def test_views_main_page_analytics_flow():
    """Тестирует сборку Главной страницы, разные часы суток и заглушки карт."""
    mock_transactions = [
        {
            "Дата операции": "15.12.2021 10:00:00",
            "Номер карты": "7197",
            "Сумма платежа": -5000.50,
            "Категория": "Супермаркеты",
        },
        {
            "Дата операции": "15.11.2021 12:00:00",
            "Номер карты": "7197",
            "Сумма платежа": -2000.00,
            "Категория": "Одежда",
        },
    ]
    mock_settings = {"user_currencies": ["RUB", "USD"], "user_stocks": ["AAPL"]}

    # 1. Проверка правильности расчетов трат, кэшбэка 1% и топ-транзакций (днем в 14:30)
    res = generate_main_page_data(
        mock_transactions, "2021-12-20 14:30:00", mock_settings
    )
    assert res["greeting"] == "Добрый день"
    assert res["cards"][0]["total_spent"] == 5000.50
    assert res["cards"][0]["cashback"] == 50.01
    assert len(res["top_transactions"]) == 1

    # 2. Проверка приветствий для остальных временных диапазонов (утро, вечер, ночь)
    assert (
        generate_main_page_data([], "2021-12-20 08:00:00", mock_settings)["greeting"]
        == "Доброе утро"
    )
    assert (
        generate_main_page_data([], "2021-12-20 19:00:00", mock_settings)["greeting"]
        == "Добрый вечер"
    )
    assert (
        generate_main_page_data([], "2021-12-20 01:00:00", mock_settings)["greeting"]
        == "Доброй ночи"
    )

    # 3. Проверка работы функции, если в выписке нет карт (заглушка 0000)
    assert (
        generate_main_page_data([], "2021-12-20 14:30:00", mock_settings)["cards"][0][
            "last_digits"
        ]
        == "0000"
    )
