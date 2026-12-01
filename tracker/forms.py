from datetime import timedelta

from django import forms
from django.utils import timezone

from .models import Task


# A date picker widget (the browser shows a calendar popup)
def date_widget():
    return forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"})


class PlanForm(forms.Form):
    """Form on the Plan page: add one task, or the same task for a date range."""

    title = forms.CharField(max_length=200)
    # initial=timezone.localdate -> the date field defaults to today
    date = forms.DateField(
        label="Date (or start date)",
        initial=timezone.localdate,
        widget=date_widget(),
    )
    end_date = forms.DateField(
        label="End date (optional - repeat the task every day until this date)",
        required=False,
        widget=date_widget(),
    )

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get("date")
        end = cleaned.get("end_date")
        if start and end:
            if end < start:
                raise forms.ValidationError("End date cannot be before the start date.")
            if end - start > timedelta(days=366):
                raise forms.ValidationError("Date range is too long (max 1 year).")
        return cleaned


class TaskEditForm(forms.ModelForm):
    """Form used to edit a single existing task."""

    class Meta:
        model = Task
        fields = ["title", "date"]
        widgets = {"date": date_widget()}
