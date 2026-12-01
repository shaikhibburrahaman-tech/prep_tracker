from django.db import models


class Task(models.Model):
    """One to-do item planned for one specific day."""

    title = models.CharField(max_length=200)
    date = models.DateField()  # the day this task is planned for
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["date", "created_at"]

    def __str__(self):
        return f"{self.title} ({self.date})"
