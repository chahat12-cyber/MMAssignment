import calendar
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class ReportPeriod:
    report_date: date
    mtd_start: date
    lmtd_start: date
    lmtd_end: date


def get_report_period(report_date: date) -> ReportPeriod:
    mtd_start = report_date.replace(day=1)
    if report_date.month == 1:
        previous_year, previous_month = report_date.year - 1, 12
    else:
        previous_year, previous_month = report_date.year, report_date.month - 1

    lmtd_start = date(previous_year, previous_month, 1)
    previous_month_days = calendar.monthrange(previous_year, previous_month)[1]
    lmtd_end = date(
        previous_year,
        previous_month,
        min(report_date.day, previous_month_days),
    )
    return ReportPeriod(report_date, mtd_start, lmtd_start, lmtd_end)
