import functools
import logging
from datetime import datetime
from typing import Any, Callable, Optional, TypeVar

import pandas as pd
from dateutil.relativedelta import relativedelta

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# Объявляем переменную типа для функций, чтобы сохранить сигнатуру
F = TypeVar("F", bound=Callable[..., Any])


def save_report_to_file(filename: Optional[Any] = None) -> Callable[..., Any]:
    """Декоратор, автоматически сохраняющий возвращаемый DataFrame в файл JSON."""

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> pd.DataFrame:
            df_res = func(*args, **kwargs)

            # Если filename передан и это строка, используем её
            if filename and isinstance(filename, str):
                out_file = filename
            else:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                out_file = f"report_{func.__name__}_{timestamp}.json"

            if isinstance(df_res, pd.DataFrame) and not df_res.empty:
                df_res.to_json(
                    out_file,
                    orient="records",
                    date_format="iso",
                    force_ascii=False,
                    indent=4,
                )
                logger.info(f"Отчет успешно сохранен в файл: {out_file}")
            return df_res

        return wrapper

    if callable(filename):
        actual_func = filename
        filename = None
        return decorator(actual_func)
    return decorator


@save_report_to_file
def spending_by_category(
    transactions: pd.DataFrame, category: str, date: Optional[str] = None
) -> pd.DataFrame:
    """
    Возвращает траты по заданной категории за последние три месяца от переданной даты.
    Если дата не передана, то берется текущая дата.
    """
    logger.info(f"Запуск отчета по категории '{category}'.")

    if date:
        try:
            end_date = datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            end_date = datetime.now()
    else:
        end_date = datetime.now()

    start_date = end_date - relativedelta(months=3)

    df = transactions.copy()
    df["Дата операции"] = pd.to_datetime(
        df["Дата операции"], dayfirst=True, errors="coerce"
    )

    # Разбиваем условия фильтрации на отдельные строки для соблюдения PEP 8
    filtered_df = df[
        (df["Дата операции"] >= start_date)
        & (df["Дата операции"] <= end_date)
        & (
            df["Категория"].astype(str).str.strip().str.lower()
            == category.strip().lower()
        )
    ]
    return filtered_df
