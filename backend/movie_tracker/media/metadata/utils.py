import re
from datetime import date, datetime


def parse_date(raw: str | None) -> date | None:
    value = None
    if parse_string(raw) and raw is not None:
        try:
            value = datetime.strptime(raw, "%d %b %Y")
        except ValueError:
            value = datetime.strptime(raw, "%Y-%m-%d")
    return value.date() if value is not None else None


def parse_string(raw: str | None) -> str | None:
    return raw if raw != "N/A" else None


def parse_int(raw: str | None) -> int:
    raw = parse_string(raw)
    return int(raw) if raw is not None else 0


def parse_float(raw: str | None) -> float:
    raw = parse_string(raw)
    return float(raw) if raw is not None else 0.0


def parse_years(raw: str | None) -> tuple[int | None, int | None]:
    if raw is None:
        return None, None

    year_end = None
    years = raw.split("–")
    year_start = int(years[0])
    if years[-1] == "-":
        year_start = int(raw[0:-1])

    if len(years) == 2 and years[1].isnumeric():
        year_end = int(years[1])

    return year_start, year_end


def convert_camelcase_to_underscore(string):
    regex = re.compile("((?<=[a-z0-9])[A-Z]|(?!^)[A-Z](?=[a-z]))")
    return regex.sub(r"_\1", string).lower()
