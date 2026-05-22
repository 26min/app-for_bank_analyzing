import os
from datetime import datetime

import pandas as pd

from src.reports import spending_by_category


def test_reports_spending_by_category_decorator_logic():
    """Тестирует фильтрацию за 3 месяца, невалидные даты и запись файла декоратором."""
    # Очищаем старые тестовые отчеты перед стартом
    for file in os.listdir("."):
        if file.startswith("report_spending_by_category") and file.endswith(".json"):
            try:
                os.remove(file)
            except OSError:
                pass

    current_date_str = datetime.now().strftime("%d.%m.%Y")

    data = {
        "Дата операции": ["20.12.2021", "15.11.2021", "10.05.2021", current_date_str],
        "Категория": ["Переводы", "Переводы", "Переводы", "Переводы"],
        "Сумма платежа": [-500, -1000, -3000, -150],
    }
    df = pd.DataFrame(data)

    # 1. Проверка работы с корректной датой (Май успешно отсекается)
    assert len(spending_by_category(df, "Переводы", date="2021-12-25")) == 2

    # 2. Проверка ухода в блок ValueError (при передаче невалидной строки даты)
    assert isinstance(
        spending_by_category(df, "Переводы", date="bad_format_date"), pd.DataFrame
    )

    # 3. Проверка работы, если дата не передана вовсе (None)
    assert isinstance(spending_by_category(df, "Переводы", date=None), pd.DataFrame)

    # 4. Проверяем, что декоратор успешно создал файл на диске
    created_files = []
    for file in os.listdir("."):
        if file.startswith("report_spending_by_category") and file.endswith(".json"):
            created_files.append(file)

    assert len(created_files) > 0
    for file in created_files:
        if os.path.exists(file):
            os.remove(file)
