import json
import os
import sys
from datetime import datetime, timezone
from urllib.parse import urlencode

from dotenv import load_dotenv
from youtrack_sdk import Client
from youtrack_sdk.entities import DurationValue, Issue, IssueWorkItem, Project


def create_client() -> Client:
    load_dotenv()
    base_url = os.environ.get("YOUTRACK_BASE_URL")
    token = os.environ.get("YOUTRACK_TOKEN")
    if not base_url:
        sys.exit("YOUTRACK_BASE_URL no está definida")
    if not token:
        sys.exit("YOUTRACK_TOKEN no está definida")
    base_url = base_url.strip()
    if not base_url.startswith(("http://", "https://")):
        base_url = "https://" + base_url
    return Client(base_url=base_url, token=token)


def get_all_projects(client: Client, page_size: int = 42) -> list[Project]:
    result: list[Project] = []
    offset = 0
    while True:
        page = client.get_projects(offset=offset, count=page_size)
        result.extend(page)
        if len(page) < page_size:
            break
        offset += page_size
    return result


def get_available_states(client: Client, page_size: int = 42) -> list[str]:
    base_url = client._base_url.rstrip("/")
    seen: set[str] = set()
    result: list[str] = []
    skip = 0
    while True:
        params = {
            "fields": "name,values(name)",
            "$top": page_size,
            "$skip": skip,
        }
        url = f"{base_url}/api/admin/customFieldSettings/bundles/state?{urlencode(params)}"
        resp = client._session.get(url)
        resp.raise_for_status()
        data = json.loads(resp.content)
        if not data:
            break
        for bundle in data:
            for val in bundle.get("values") or []:
                name = val.get("name")
                if name and name not in seen:
                    seen.add(name)
                    result.append(name)
        if len(data) < page_size:
            break
        skip += page_size
    return sorted(result)


def get_my_issues(client: Client, page_size: int = 42) -> list[Issue]:
    result: list[Issue] = []
    offset = 0
    while True:
        page = client.get_issues(query="Assignee: me", offset=offset, count=page_size)
        result.extend(page)
        if len(page) < page_size:
            break
        offset += page_size
    result.sort(key=lambda i: (i.updated is None, -(i.updated.timestamp() if i.updated else 0)))
    return result


def get_issue_state(issue: Issue) -> str:
    for cf in issue.custom_fields or []:
        if getattr(cf, "type", None) == "StateIssueCustomField" and getattr(cf, "value", None):
            return getattr(cf.value, "name", None) or "—"
    return "—"


def log_work_item(
    client: Client,
    issue_id: str,
    minutes: int,
    text: str,
    date: datetime | None = None,
) -> IssueWorkItem:
    if date is None:
        date = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    wi = IssueWorkItem(
        duration=DurationValue(minutes=minutes),
        date=date,
        text=text or None,
    )
    return client.create_issue_work_item(issue_id=issue_id, issue_work_item=wi)
