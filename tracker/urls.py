from django.urls import path
from django.views.generic import RedirectView

from . import views

urlpatterns = [
    # "/" redirects to "/today/"
    path("", RedirectView.as_view(pattern_name="today", permanent=False), name="home"),

    # The three main pages
    path("plan/", views.plan, name="plan"),
    path("today/", views.today, name="today"),
    path("report/", views.report, name="report"),

    # Actions
    path("task/<int:pk>/edit/", views.edit_task, name="edit_task"),
    path("task/<int:pk>/delete/", views.delete_task, name="delete_task"),
    path("task/<int:pk>/toggle/", views.toggle_task, name="toggle_task"),
]
