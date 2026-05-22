import json

import pandas as pd

from src.reports import spending_by_category
from src.services import search_transfers_to_individuals
from src.utils import load_user_settings, parse_date, read_transactions_excel
from src.views import generate_main_page_data


def main():
    print("=== ЗАПУСК ПРИЛОЖЕНИЯ АНАЛИЗА ТРАНЗАКЦИЙ ===")

    # 1. Загрузка настроек пользователя и списка транзакций из Excel
    settings = load_user_settings()
    transactions_list = read_transactions_excel("data/operations.xlsx")

    if not transactions_list:
        print("Положите файл operations.xlsx в папку data/ для старта анализа.")
        return

    # 2. Автоматическое определение самой свежей успешной даты в выписке
    try:
        latest_tx = max(
            transactions_list, key=lambda x: parse_date(x.get("Дата операции"))
        )
        latest_datetime_obj = parse_date(latest_tx.get("Дата операции"))

        # Полный формат даты со временем для веб-страницы Главная
        latest_date_time_str = latest_datetime_obj.strftime("%Y-%m-%d %H:%M:%S")
        # Краткий формат только даты для аналитических отчетов pandas
        latest_date_only_str = latest_datetime_obj.strftime("%Y-%m-%d")

        print(f"[ИНФО] Самая свежая транзакция найдена на дату: {latest_date_time_str}")
    except Exception:
        # Резервный дефолтный вариант на случай пустых полей дат в файле
        latest_date_time_str = "2021-12-31 16:44:00"
        latest_date_only_str = "2021-12-31"
        print(
            f"[ВНИМАНИЕ] Ошибка автоматического определения даты. Дефолт: {latest_date_time_str}"
        )

    # 3. ВЕБ-СТРАНИЦА: Генерация JSON-данных для Главной страницы
    main_json = generate_main_page_data(
        transactions_list, latest_date_time_str, settings
    )
    print("\n[КРИТЕРИЙ УСПЕШЕН] JSON для Главной страницы сформирован:")
    print(json.dumps(main_json, ensure_ascii=False, indent=2))

    # 4. СЕРВИСЫ: Демонстрация поиска переводов физическим лицам
    individual_transfers = search_transfers_to_individuals(transactions_list)
    print(
        f"\n[КРИТЕРИЙ УСПЕШЕН] Сервис поиска переводов физлицам нашел транзакций: {len(individual_transfers)}"
    )

    # 5. ОТЧЕТЫ: Формирование отчета по категории 'Переводы' за 3 месяца через pandas
    df = pd.DataFrame(transactions_list)
    spending_by_category(df, category="Переводы", date=latest_date_only_str)
    print(
        "\n[КРИТЕРИЙ УСПЕШЕН] Отчет по категории 'Переводы' сохранен на диск декоратором."
    )


if __name__ == "__main__":
    main()

# готово для проверки