PERIOD__WEEK = "week"
PERIOD__MONTH = "month"
PERIOD__THREE_MONTHS = "3_months"

PERIOD__DEFAULT = PERIOD__MONTH

PERIOD__LABELS = [
    (PERIOD__WEEK, "Week"),
    (PERIOD__MONTH, "Month"),
    (PERIOD__THREE_MONTHS, "3 Months"),
]

# Amount of days (including today) each period covers
PERIOD__DAYS = {
    PERIOD__WEEK: 7,
    PERIOD__MONTH: 30,
    PERIOD__THREE_MONTHS: 90,
}

# Rows older than this are pruned by the daily job
RETENTION__DAYS = 365
