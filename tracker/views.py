import calendar
from datetime import date, timedelta

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import PlanForm, TaskEditForm
from .models import Task
from .utils import get_month_summary


# ---------------------------------------------------------------
# 1. PLAN PAGE  (/plan/)
# ---------------------------------------------------------------
def plan(request):
    if request.method == "POST":
        form = PlanForm(request.POST)
        if form.is_valid():
            title = form.cleaned_data["title"]
            start = form.cleaned_data["date"]
            # If no end date is given, we only add one task (start == end)
            end = form.cleaned_data["end_date"] or start

            # Make one Task object for every day from start to end
            new_tasks = []
            current = start
            while current <= end:
                new_tasks.append(Task(title=title, date=current))
                current += timedelta(days=1)
            Task.objects.bulk_create(new_tasks)

            if len(new_tasks) == 1:
                messages.success(request, "Task added.")
            else:
                messages.success(request, f"Task added for {len(new_tasks)} days.")
            return redirect("plan")
    else:
        form = PlanForm()

    # Upcoming tasks (today and later), grouped by date
    today = timezone.localdate()
    upcoming = Task.objects.filter(date__gte=today).order_by("date", "created_at")
    grouped = {}  # {date: [task, task, ...]}
    for task in upcoming:
        grouped.setdefault(task.date, []).append(task)

    return render(request, "tracker/plan.html", {"form": form, "grouped": grouped})


def edit_task(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if request.method == "POST":
        form = TaskEditForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, "Task updated.")
            return redirect("plan")
    else:
        form = TaskEditForm(instance=task)
    return render(request, "tracker/edit_task.html", {"form": form, "task": task})


@require_POST  # deleting must be a POST request (safer than a link)
def delete_task(request, pk):
    task = get_object_or_404(Task, pk=pk)
    task.delete()
    messages.success(request, "Task deleted.")
    return redirect("plan")


# ---------------------------------------------------------------
# 2. TODAY PAGE  (/today/)
# ---------------------------------------------------------------
def today(request):
    today_date = timezone.localdate()
    tasks = Task.objects.filter(date=today_date)

    total = tasks.count()
    done = tasks.filter(is_completed=True).count()
    percent = int(done / total * 100) if total else 0

    context = {
        "today": today_date,
        "tasks": tasks,
        "total": total,
        "done": done,
        "percent": percent,
        "all_done": total > 0 and done == total,
    }
    return render(request, "tracker/today.html", context)


@require_POST
def toggle_task(request, pk):
    """Flip a task between complete and incomplete."""
    task = get_object_or_404(Task, pk=pk)
    task.is_completed = not task.is_completed
    task.save()
    return redirect("today")


# ---------------------------------------------------------------
# 3. REPORT PAGE  (/report/)
# ---------------------------------------------------------------
def report(request):
    today_date = timezone.localdate()

    # Read ?year=2026&month=11 from the URL; fall back to the current month
    try:
        year = int(request.GET.get("year", today_date.year))
        month = int(request.GET.get("month", today_date.month))
        date(year, month, 1)  # raises ValueError if invalid
    except ValueError:
        year, month = today_date.year, today_date.month

    # Which day did the user click? (?day=16)
    selected = None
    day_param = request.GET.get("day")
    if day_param:
        try:
            selected = date(year, month, int(day_param))
        except ValueError:
            selected = None

    # Previous / next month (handle December -> January and the reverse)
    prev_year, prev_month = (year - 1, 12) if month == 1 else (year, month - 1)
    next_year, next_month = (year + 1, 1) if month == 12 else (year, month + 1)

    # Status of every day that has tasks in this month
    days = get_month_summary(year, month)

    # Build the calendar grid: a list of weeks, each week = 7 cells
    weeks = []
    for week in calendar.Calendar(firstweekday=0).monthdayscalendar(year, month):
        row = []
        for day_number in week:
            if day_number == 0:  # 0 means "empty cell" (not in this month)
                row.append(None)
                continue
            d = date(year, month, day_number)
            info = days.get(d)
            row.append({
                "day": day_number,
                "status": info["status"] if info else "grey",
                "total": info["total"] if info else 0,
                "done": info["done"] if info else 0,
                "is_today": d == today_date,
                "is_selected": d == selected,
            })
        weeks.append(row)

    # Monthly summary
    total_days = len(days)
    green_days = sum(1 for i in days.values() if i["status"] == "green")
    red_days = sum(1 for i in days.values() if i["status"] == "red")
    total_tasks = sum(i["total"] for i in days.values())
    done_tasks = sum(i["done"] for i in days.values())
    # Completion % = completed tasks / all tasks planned in the month
    percent = int(done_tasks / total_tasks * 100) if total_tasks else 0

    selected_tasks = Task.objects.filter(date=selected) if selected else None

    context = {
        "year": year,
        "month": month,
        "month_name": calendar.month_name[month],
        "weekday_names": list(calendar.day_abbr),  # Mon, Tue, ...
        "weeks": weeks,
        "prev_year": prev_year, "prev_month": prev_month,
        "next_year": next_year, "next_month": next_month,
        "total_days": total_days,
        "green_days": green_days,
        "red_days": red_days,
        "percent": percent,
        "selected": selected,
        "selected_tasks": selected_tasks,
    }
    return render(request, "tracker/report.html", context)
