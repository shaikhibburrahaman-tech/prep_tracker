from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Task
from .utils import get_day_status, get_month_summary


class DayStatusLogicTests(TestCase):
    """Tests for the green / red / grey rule."""

    def test_grey_when_no_tasks(self):
        self.assertEqual(get_day_status(total=0, completed=0), "grey")

    def test_green_when_all_completed(self):
        self.assertEqual(get_day_status(total=3, completed=3), "green")

    def test_red_when_one_not_completed(self):
        self.assertEqual(get_day_status(total=3, completed=2), "red")

    def test_red_when_none_completed(self):
        self.assertEqual(get_day_status(total=2, completed=0), "red")

    def test_month_summary_green_and_red_days(self):
        today = timezone.localdate()
        Task.objects.create(title="A", date=today, is_completed=True)
        Task.objects.create(title="B", date=today, is_completed=True)

        other = today.replace(day=1) if today.day != 1 else today.replace(day=2)
        Task.objects.create(title="C", date=other, is_completed=True)
        Task.objects.create(title="D", date=other, is_completed=False)

        summary = get_month_summary(today.year, today.month)
        self.assertEqual(summary[today]["status"], "green")
        self.assertEqual(summary[other]["status"], "red")

    def test_past_day_with_incomplete_task_stays_red(self):
        past = timezone.localdate() - timedelta(days=3)
        Task.objects.create(title="Missed", date=past, is_completed=False)
        summary = get_month_summary(past.year, past.month)
        self.assertEqual(summary[past]["status"], "red")

    def test_today_status_is_live(self):
        today = timezone.localdate()
        task = Task.objects.create(title="Study", date=today)
        self.assertEqual(get_month_summary(today.year, today.month)[today]["status"], "red")

        task.is_completed = True
        task.save()
        self.assertEqual(get_month_summary(today.year, today.month)[today]["status"], "green")


class ViewTests(TestCase):
    def test_root_redirects_to_today(self):
        response = self.client.get("/")
        self.assertRedirects(response, "/today/")

    def test_toggle_task(self):
        task = Task.objects.create(title="Study", date=timezone.localdate())
        self.client.post(reverse("toggle_task", args=[task.pk]))
        task.refresh_from_db()
        self.assertTrue(task.is_completed)

    def test_date_range_creates_multiple_tasks(self):
        today = timezone.localdate()
        self.client.post(reverse("plan"), {
            "title": "Revise Python",
            "date": today.isoformat(),
            "end_date": (today + timedelta(days=2)).isoformat(),
        })
        self.assertEqual(Task.objects.count(), 3)

    def test_report_page_loads(self):
        self.assertEqual(self.client.get(reverse("report")).status_code, 200)
