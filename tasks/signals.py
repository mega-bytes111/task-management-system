from django.conf import settings
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import GraphSyncEvent, Task


@receiver(post_save, sender=Task, dispatch_uid="graph_task_saved")
def queue_task_save(sender, instance, using, raw, **kwargs):
    # Fixture loading ke raw saves ko normal application sync nahi maan rahe.
    if raw:
        return

    GraphSyncEvent.objects.using(using).create(
        entity_type=GraphSyncEvent.EntityType.TASK,
        entity_id=instance.pk,
    )


@receiver(post_delete, sender=Task, dispatch_uid="graph_task_deleted")
def queue_task_delete(sender, instance, using, **kwargs):
    GraphSyncEvent.objects.using(using).create(
        entity_type=GraphSyncEvent.EntityType.TASK,
        entity_id=instance.pk,
    )


@receiver(
    post_delete,
    sender=settings.AUTH_USER_MODEL,
    dispatch_uid="graph_user_deleted",
)
def queue_user_delete(sender, instance, using, **kwargs):
    GraphSyncEvent.objects.using(using).create(
        entity_type=GraphSyncEvent.EntityType.USER,
        entity_id=instance.pk,
    )