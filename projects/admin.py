
# Register your models here.

from django.contrib import admin

from projects.models import Project, Task


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "status", "start_date", "end_date"]
    list_filter = ["status"]
    search_fields = ["name"]


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ["id", "title", "project", "assignee", "priority", "status", "due_date"]
    list_filter = ["status", "priority", "project"]
    search_fields = ["title", "assignee"]
