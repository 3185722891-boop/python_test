from __future__ import annotations

import argparse
import csv
import json
import time
from collections import OrderedDict
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


PAGE_URL = "https://www.chinamoney.com.cn/english/bdInfo/"
BASE_URL = "https://www.chinamoney.com.cn/ags/ms/cm-u-bond-md/BondMarketInfoListEN"

BOND_TYPE_TREASURY = "100001"
DEFAULT_ISSUE_YEAR = "2023"
DEFAULT_PAGE_SIZE = 15
DEFAULT_OUTPUT = Path("treasury_bond_2023.csv")

CSV_COLUMNS = [
    "ISIN",
    "Bond Code",
    "Issuer",
    "Bond Type",
    "Issue Date",
    "Latest Rating",
]

FIELD_MAP = OrderedDict(
    [
        ("ISIN", "isin"),
        ("Bond Code", "bondCode"),
        ("Issuer", "entyFullName"),
        ("Bond Type", "bondType"),
        ("Issue Date", "issueStartDate"),
        ("Latest Rating", "debtRtng"),
    ]
)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
    ),
    "Referer": PAGE_URL,
    "Accept": "application/json, text/javascript, */*; q=0.01",
}


def fetch_json(params: dict[str, Any], retries: int = 3, timeout: int = 15) -> dict[str, Any]:
    """Request JSON data from the public ChinaMoney bond API."""
    url = BASE_URL + "?" + urlencode(params)

    last_error: Exception | None = None
    for attempt in range(retries):
        try:
            request = Request(url, headers=HEADERS)
            with urlopen(request, timeout=timeout) as response:
                body = response.read().decode("utf-8")
            return json.loads(body)
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_error = exc
            if attempt < retries - 1:
                time.sleep(1 + attempt)

    raise RuntimeError(f"Failed to request ChinaMoney API: {last_error}") from last_error


def fetch_page(
    page_no: int,
    issue_year: str = DEFAULT_ISSUE_YEAR,
    page_size: int = DEFAULT_PAGE_SIZE,
) -> dict[str, Any]:
    """Fetch one result page for Treasury Bond records."""
    params = {
        "bondType": BOND_TYPE_TREASURY,
        "issueYear": issue_year,
        "pageSize": page_size,
        "pageNo": page_no,
    }
    return fetch_json(params)


def convert_row(raw: dict[str, Any]) -> dict[str, str]:
    """Map API fields to the exact CSV columns required by the question."""
    return {csv_column: str(raw.get(api_key) or "") for csv_column, api_key in FIELD_MAP.items()}


def fetch_all_rows(
    issue_year: str = DEFAULT_ISSUE_YEAR,
    page_size: int = DEFAULT_PAGE_SIZE,
    sleep_seconds: float = 0.2,
) -> list[dict[str, str]]:
    """Fetch all Treasury Bond rows for the given issue year."""
    rows: list[dict[str, str]] = []
    page_no = 1
    total: int | None = None

    while True:
        payload = fetch_page(page_no=page_no, issue_year=issue_year, page_size=page_size)
        head = payload.get("head", {})
        if str(head.get("rep_code", "200")) != "200":
            raise RuntimeError(f"API returned an error: {head}")

        data = payload.get("data", {})
        raw_rows = data.get("resultList") or []
        if total is None and data.get("total") is not None:
            total = int(data["total"])

        if not raw_rows:
            break

        rows.extend(convert_row(item) for item in raw_rows)
        if total is not None and len(rows) >= total:
            rows = rows[:total]
            break

        page_no += 1
        time.sleep(sleep_seconds)

    return rows


def save_csv(rows: list[dict[str, str]], output: str | Path = DEFAULT_OUTPUT) -> Path:
    """Save rows as a valid CSV file using the required column order."""
    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    return output_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Fetch Treasury Bond data from ChinaMoney.")
    parser.add_argument("--year", default=DEFAULT_ISSUE_YEAR, help="Issue year, default: 2023")
    parser.add_argument("--page-size", type=int, default=DEFAULT_PAGE_SIZE, help="Page size, default: 15")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="Output CSV path")
    args = parser.parse_args(argv)

    rows = fetch_all_rows(issue_year=args.year, page_size=args.page_size)
    output = save_csv(rows, args.output)
    print(f"Saved {len(rows)} rows to {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

