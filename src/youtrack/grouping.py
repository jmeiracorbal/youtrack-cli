from datetime import date, datetime
from typing import Literal

GroupBy = Literal["day", "week", "month"]

PeriodKey = date | tuple[int, int]


def group_by_period(
    entries: list[tuple[datetime, int, str]],
    group_by: GroupBy,
) -> dict[tuple[PeriodKey, str], int]:
    aggregated: dict[tuple[PeriodKey, str], int] = {}
    for dt, minutes, project in entries:
        if group_by == "day":
            period_key: PeriodKey = dt.date()
        elif group_by == "week":
            period_key = (dt.isocalendar().year, dt.isocalendar().week)
        else:
            period_key = (dt.year, dt.month)
        key = (period_key, project)
        aggregated[key] = aggregated.get(key, 0) + minutes
    return aggregated
