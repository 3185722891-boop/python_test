from __future__ import annotations

import re
from typing import Any


CUSTOM_PATTERN = "*自定义*"


def remove_spaces(text: str) -> str:
    """Remove all whitespace so Chinese dates split by line breaks can still match."""
    return re.sub(r"\s+", "", text)


def format_chinese_date(match: tuple[str, str, str]) -> str:
    year, month, day = match
    return f"{int(year):04d}-{int(month):02d}-{int(day):02d}"


def extract_stock_code(text: str) -> str | None:
    """Extract a stock code such as 600900.SH from the announcement text."""
    match = re.search(r"股票代码[:：]\s*([0-9]{6}\.(?:SH|SZ|BJ))", text, flags=re.I)
    return match.group(1).upper() if match else None


def extract_conversion_period(text: str) -> list[str]:
    """Extract the first two Chinese dates after '换股期限' and format them."""
    compact_text = remove_spaces(text)
    start = compact_text.find("换股期限")
    search_area = compact_text[start:] if start >= 0 else compact_text
    matches = re.findall(r"(\d{4})年(\d{1,2})月(\d{1,2})日", search_area)
    return [format_chinese_date(item) for item in matches[:2]]


def extract_after_key(text: str, key: str) -> str | None:
    """Fallback custom extractor: return text after 'key:' until punctuation or line end."""
    pattern = re.escape(key) + r"[:：]\s*(.+?)(?:。|；|;|\n|$)"
    match = re.search(pattern, text, flags=re.S)
    return match.group(1).strip() if match else None


def normalize_regex_matches(matches: list[Any]) -> Any:
    if not matches:
        return []

    values: list[Any] = []
    for match in matches:
        if isinstance(match, tuple):
            if len(match) == 1:
                values.append(match[0])
            else:
                values.append([item for item in match if item])
        else:
            values.append(match)

    return values[0] if len(values) == 1 else values


def apply_regex(text: str, pattern: str) -> Any:
    """Apply a normal regex rule."""
    matches = re.findall(pattern, text, flags=re.S)
    return normalize_regex_matches(matches)


def apply_custom(text: str, key: str) -> Any:
    """Apply custom field extraction logic."""
    if key == "标的证券":
        return extract_stock_code(text)
    if key == "换股期限":
        return extract_conversion_period(text)
    return extract_after_key(text, key)


def reg_search(text: str, regex_list: list[dict[str, str]]) -> list[dict[str, Any]]:
    """Search text with a list of regex/custom extraction rules."""
    result: list[dict[str, Any]] = []

    for rule in regex_list:
        item: dict[str, Any] = {}
        for key, pattern in rule.items():
            if pattern == CUSTOM_PATTERN:
                item[key] = apply_custom(text, key)
            else:
                item[key] = apply_regex(text, pattern)
        result.append(item)

    return result


def main() -> int:
    sample_text = """
    标的证券：本期发行的证券为可交换为发行人所持中国长江电力股份
    有限公司股票（股票代码：600900.SH，股票简称：长江电力）的可交换公司债
    券。
    换股期限：本期可交换公司债券换股期限自可交换公司债券发行结束
    之日满 12 个月后的第一个交易日起至可交换债券到期日止，即 2023 年 6 月 2
    日至 2027 年 6 月 1 日止。
    """
    sample_rules = [{"标的证券": CUSTOM_PATTERN, "换股期限": CUSTOM_PATTERN}]
    print(reg_search(sample_text, sample_rules))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

