from django.contrib import admin
from .models import Project, Task, TaskComment, Notification


class TaskInline(admin.TabularInline):
    model = Task
    extra = 0


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ["name", "owner", "task_count", "created_at"]
    inlines = [TaskInline]


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ["title", "project", "status", "assigned_to", "due_date"]
    list_filter = ["status", "project"]


admin.site.register(TaskComment)
admin.site.register(Notification)
