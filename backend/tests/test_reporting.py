from datetime import date

import pytest

from app.reporting import ReportPeriod, get_report_period


@pytest.mark.parametrize(
    ("report_date", "expected"),
    [
        (
            date(2026, 12, 6),
            ReportPeriod(
                report_date=date(2026, 12, 6),
                mtd_start=date(2026, 12, 1),
                lmtd_start=date(2026, 11, 1),
                lmtd_end=date(2026, 11, 6),
            ),
        ),
        (
            date(2026, 5, 31),
            ReportPeriod(
                report_date=date(2026, 5, 31),
                mtd_start=date(2026, 5, 1),
                lmtd_start=date(2026, 4, 1),
                lmtd_end=date(2026, 4, 30),
            ),
        ),
        (
            date(2024, 3, 31),
            ReportPeriod(
                report_date=date(2024, 3, 31),
                mtd_start=date(2024, 3, 1),
                lmtd_start=date(2024, 2, 1),
                lmtd_end=date(2024, 2, 29),
            ),
        ),
        (
            date(2026, 1, 31),
            ReportPeriod(
                report_date=date(2026, 1, 31),
                mtd_start=date(2026, 1, 1),
                lmtd_start=date(2025, 12, 1),
                lmtd_end=date(2025, 12, 31),
            ),
        ),
    ],
)
def test_report_period_handles_calendar_boundaries(report_date, expected):
    assert get_report_period(report_date) == expected
