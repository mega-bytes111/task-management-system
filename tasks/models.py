from django.db import models
from django.conf import settings
from django.db import router, transaction

class Task(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_tasks'
    )

    assigned_by_label = models.CharField(
    max_length=100,
    blank=True,
    default=''
    )

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    deadline = models.DateField(
        null=True,
        blank=True
    )
    def save(self, *args, **kwargs):
        database = kwargs.get("using") or router.db_for_write(
            type(self), instance=self
        )

        # Task aur uska sync event ek SQLite transaction mein save honge.
        with transaction.atomic(using=database):
            return super().save     (*args, **kwargs)
    def __str__(self):
        return self.title

class Notification(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )

    task = models.ForeignKey(
        Task,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="notifications",
    )

    message = models.TextField()

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.message


class ChatMessage(models.Model):
    class Role(models.TextChoices):
        USER = "user", "User"
        ASSISTANT = "assistant", "Assistant"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="chat_messages",
    )

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
    )

    text = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]

    def __str__(self):
        return f"{self.user} - {self.role}"    


class GraphSyncEvent(models.Model):
    class EntityType(models.TextChoices):
        TASK = "task", "Task"
        USER = "user", "User"

    entity_type = models.CharField(
        max_length=10,
        choices=EntityType.choices,
    )

    # Django task ID ya user ID. ForeignKey nahi hai, kyunki
    # original object delete hone ke baad bhi event rehna chahiye.
    entity_id = models.PositiveBigIntegerField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.entity_type}: {self.entity_id}"