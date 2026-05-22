import logging
import re
from typing import Any, Dict, List

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def search_transfers_to_individuals(
    transactions: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """
    Ищет переводы физическим лицам по всей выписке без привязки к датам.
    Критерий: Категория == 'Переводы', в Описании есть Имя и Инициал фамилии с точкой ('Валерий А.').
    Использует элементы функционального программирования (filter).
    """
    logger.info("Запуск сервиса поиска переводов физическим лицам.")

    # Регулярное выражение: Имя с заглавной буквы + один пробел + заглавная буква Инициала с точкой
    name_pattern = re.compile(r"[А-ЯЁ][а-яё]+\s[А-ЯЁ]\.")

    # Объявляем вложенную предикатную функцию согласно требованиям PEP 8 (правило E731)
    def is_individual_transfer(t: Dict[str, Any]) -> bool:
        category = str(t.get("Категория", "")).strip().lower()
        description = str(t.get("Описание", "")).strip()

        return category == "переводы" and bool(name_pattern.search(description))

    # Применяем функциональный подход: фильтруем исходный итерируемый список
    result = list(filter(is_individual_transfer, transactions))
    logger.info(f"Поиск переводов физлицам завершен. Найдено транзакций: {len(result)}")
    return result
