import json
from datetime import datetime, timezone
from urllib.parse import urlencode
from typing import Sequence

from youtrack_sdk import Client
from youtrack_sdk.entities import IssueWorkItem


WORK_ITEMS_PAGE_SIZE = 42
WORK_ITEMS_FIELDS = "id,date,duration(minutes),issue(idReadable,project(id,name,shortName))"


def get_work_items(
    client: Client,
    start_date: str,
    end_date: str,
) -> list[dict]:
    base_url = client._base_url.rstrip("/")
    result: list[dict] = []
    skip = 0
    while True:
        params: dict = {
            "author": "me",
            "startDate": start_date,
            "endDate": end_date,
            "fields": WORK_ITEMS_FIELDS,
            "$top": WORK_ITEMS_PAGE_SIZE,
            "$skip": skip,
        }
        url = f"{base_url}/api/workItems?{urlencode(params)}"
        resp = client._session.get(url)
        resp.raise_for_status()
        data = json.loads(resp.content)
        if not data:
            break
        result.extend(data)
        if len(data) < WORK_ITEMS_PAGE_SIZE:
            break
        skip += WORK_ITEMS_PAGE_SIZE
    return result


def work_items_to_entries(items: list[dict]) -> list[tuple[datetime, int, str]]:
    out: list[tuple[datetime, int, str]] = []
    for wi in items:
        date_ms = wi.get("date")
        duration = wi.get("duration") or {}
        minutes = duration.get("minutes") or 0
        if date_ms is None:
            continue
        issue = wi.get("issue") or {}
        project = issue.get("project") or {}
        project_label = project.get("shortName") or project.get("name") or "—"
        dt = datetime.fromtimestamp(date_ms / 1000.0, tz=timezone.utc)
        out.append((dt, minutes, project_label))
    return out


def issue_work_items_to_entries(
    work_items: Sequence[IssueWorkItem],
    project_label: str,
) -> list[tuple[datetime, int, str]]:
    out: list[tuple[datetime, int, str]] = []
    for wi in work_items:
        if wi.date is None:
            continue
        minutes = wi.duration.minutes if wi.duration else 0
        out.append((wi.date, minutes, project_label))
    return out
