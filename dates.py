"""Date parsing that behaves the same on every pandas version.

pandas 3 applies ``dayfirst=True`` even to ISO dates, so ``2024-01-14`` becomes
an invalid date and ``2024-01-03`` is read as 3 January 2024. Parsing each value
with explicit formats avoids that and keeps day-first input like 03/06/2024.
"""

from datetime import datetime

import pandas as pd

FORMATS = (
    "%Y-%m-%d",
    "%Y/%m/%d",
    "%Y.%m.%d",
    "%d/%m/%Y",
    "%d-%m-%Y",
    "%d.%m.%Y",
    "%d/%m/%y",
    "%d-%m-%y",
    "%b %d, %Y",
    "%d %b %Y",
    "%B %d, %Y",
    "%d %B %Y",
)


def parse_date(value):
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return pd.NaT
    text = str(value).strip()
    if not text:
        return pd.NaT
    for fmt in FORMATS:
        try:
            return pd.Timestamp(datetime.strptime(text, fmt))
        except ValueError:
            continue
    try:
        return pd.to_datetime(text, errors="coerce")
    except (ValueError, OverflowError):
        return pd.NaT


def parse_series(series):
    return series.map(parse_date)
