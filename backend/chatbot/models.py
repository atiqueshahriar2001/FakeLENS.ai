from django.conf import settings
from django.db import models

<<<<<<< HEAD
class Conversation(models.Model):
=======

class Conversation(models.Model):
    """A chat thread. Scoped to one user; nobody else can read it."""

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="conversations",
    )
    title = models.CharField(max_length=200, default="New analysis")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-updated_at",)
        indexes = [models.Index(fields=["user", "-updated_at"])]

    def __str__(self):
        return f"{self.user_id}: {self.title}"

    def touch(self):
<<<<<<< HEAD
        self.save(update_fields=["updated_at"])

    def derive_title(self, text):
=======
        """Bumps updated_at so the sidebar re-sorts after a new turn."""
        self.save(update_fields=["updated_at"])

    def derive_title(self, text):
        """First line of the first user message becomes the thread title."""
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
        candidate = " ".join(str(text).split())[:120].strip()
        if candidate:
            self.title = candidate[:56]
            self.save(update_fields=["title", "updated_at"])

<<<<<<< HEAD
class Message(models.Model):
=======

class Message(models.Model):
    """One turn. `role` matches the frontend's bubble types."""

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    class Role(models.TextChoices):
        USER = "user", "User"
        ASSISTANT = "assistant", "Assistant"
        SYSTEM = "system", "System"

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="messages",
    )
    role = models.CharField(max_length=16, choices=Role.choices)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("created_at", "id")
        indexes = [models.Index(fields=["conversation", "created_at"])]

    def __str__(self):
        return f"{self.role}: {self.content[:48]}"
