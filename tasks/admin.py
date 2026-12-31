import logging

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.contrib import admin
from django.db import transaction

from .models import Notification, Task


logger = logging.getLogger(__name__)


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "user",
        "assigned_by",
        "assigned_by_label",
        "deadline",
        "is_completed",
        "created_at",
    )

    list_filter = ("is_completed", "deadline")
    search_fields = ("title", "user__username")
    readonly_fields = ("assigned_by",)

    def save_model(self, request, obj, form, change):
        # Naya task ya task ka user change hone par.
        assignment_changed = not change or "user" in form.changed_data

        if assignment_changed:
            obj.assigned_by = request.user if obj.user else None

            if obj.user:
                if not obj.assigned_by_label or (
                    change and "assigned_by_label" not in form.changed_data
                ):
                    obj.assigned_by_label = "Admin"
            else:
                obj.assigned_by_label = ""

        super().save_model(request, obj, form, change)

        if assignment_changed and obj.user_id:
            user_id = obj.user_id
            message = f"You have been assigned a task: {obj.title}"

            # Notification task assignment ki transaction mein save hoti hai.
            Notification.objects.create(
                user_id=user_id,
                task=obj,
                message=message,
            )

            # Live event transaction commit hone ke baad bhejo.
            def send_notification():
                try:
                    channel_layer = get_channel_layer()

                    if channel_layer is None:
                        logger.warning("Notification channel layer unavailable.")
                        return

                    async_to_sync(channel_layer.group_send)(
                        f"task_notifications_{user_id}",
                        {
                            "type": "task_notification",
                            "message": message,
                        },
                    )
                except Exception:
                    # Live event fail hone par saved history available rahegi.
                    logger.exception("Failed to send live task notification.")

            transaction.on_commit(send_notification)


admin.site.site_header = "Task Manager Admin"
admin.site.site_title = "Task Manager"
admin.site.index_title = "Administration"