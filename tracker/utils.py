"""
Helper functions for the green / red / grey day logic.
Kept separate from views.py so they are easy to test.
"""
import calendar
from datetime import date

from .models import Task


def get_day_status(total, completed):
    """
    Decide the colour of one day.
      grey  -> no tasks planned
      green -> has tasks and ALL are completed
      red   -> has tasks and at least one is NOT completed
    """
    if total == 0:
        return "grey"
    if completed == total:
        return "green"
    return "red"


def get_month_summary(year, month):
    """
    Return a dict for the days that have tasks in the given month:
        { date(2026, 11, 16): {"total": 5, "done": 3, "status": "red"}, ... }
    Days with no tasks are not in the dict (the view treats them as grey).

    Past days with incomplete tasks stay red automatically, because the
    status is computed only from the task data. Today is always "live".
    """
    last_day = calendar.monthrange(year, month)[1]
    first = date(year, month, 1)
    last = date(year, month, last_day)

    counts = {}
    for task in Task.objects.filter(date__range=(first, last)):
        info = counts.setdefault(task.date, {"total": 0, "done": 0})
        info["total"] += 1
        if task.is_completed:
            info["done"] += 1

    for info in counts.values():
        info["status"] = get_day_status(info["total"], info["done"])
    return counts
