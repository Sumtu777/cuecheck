from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """A CueCheck user. The role decides what they may do (US-02)."""

    class Role(models.TextChoices):
        EDITOR = "editor", "Editor"
        REVIEWER = "reviewer", "Reviewer"
        ADMIN = "admin", "Admin"

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.EDITOR)