import ast

from django.conf import settings
from django.contrib import admin, messages
from django.utils.safestring import mark_safe
from django_celery_beat.models import ClockedSchedule, IntervalSchedule, SolarSchedule
from django_celery_results.admin import TaskResultAdmin
from django_celery_results.models import TaskResult

from movie_tracker_config.celery_app import app


def retry_celery_task_admin_action(_, request, queryset):
    success_messages = []
    error_messages = []
    for task_result in queryset:
        try:
            meta = app.backend.get_task_meta(task_result.task_id)
            task = app.tasks[meta["task_name"]]
            task.apply_async(args=ast.literal_eval(meta["args"]), kwargs=ast.literal_eval(meta["kwargs"]))
            success_messages.append(f"Task {task_result.task_id}: Successfully sent to queue for retry.")

        except Exception as e:
            error_messages.append(f"Task {task_result.task_id}: Unable to process. Error: {e}")

    messages.success(request, mark_safe("<br>".join(success_messages)))
    messages.error(request, mark_safe("<br>".join(error_messages)))


retry_celery_task_admin_action.short_description = "Force Retry Task"  # type: ignore


class CustomTaskResultAdmin(TaskResultAdmin):
    actions = (retry_celery_task_admin_action,)


admin.site.unregister(TaskResult)
admin.site.register(TaskResult, CustomTaskResultAdmin)
admin.site.unregister(ClockedSchedule)
admin.site.unregister(IntervalSchedule)
admin.site.unregister(SolarSchedule)

admin.site.site_header = f"Movie Tracker Administration ({settings.APP_VERSION})"
admin.site.site_title = "Movie Tracker Administration"
admin.site.index_title = f"Welcome to Movie Tracker Administration ({settings.APP_VERSION})"
