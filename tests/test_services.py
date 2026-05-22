# import pytest

from src.services import search_transfers_to_individuals


def test_services_individual_transfers_search_logic():
    """Тестирует нахождение переводов физическим лицам по шаблону Имя Ф."""
    mock_transactions = [
        {"Категория": "Переводы", "Описание": "Валерий А.", "Сумма платежа": -500},
        {"Категория": "Переводы", "Описание": "Ольга П.", "Сумма платежа": -1200},
        {
            "Категория": "Переводы",
            "Описание": "Перевод на карту Tinkoff",
            "Сумма платежа": -2000,
        },
        {
            "Категория": "Супермаркеты",
            "Описание": "Александр С.",
            "Сумма платежа": -350,
        },
    ]

    result = search_transfers_to_individuals(mock_transactions)
    assert len(result) == 2
    assert result[0]["Описание"] == "Валерий А."
    assert result[1]["Описание"] == "Ольга П."
