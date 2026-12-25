from datetime import timedelta

from django.db import models
from django.utils import timezone


class LoginAttempt(models.Model):
    """Recent failed logins, kept in the database because each server instance has its own memory."""

    LIMIT = 10
    WINDOW = timedelta(minutes=15)

    email = models.EmailField(db_index=True)
    created_at = models.DateTimeField(default=timezone.now, db_index=True)

    @classmethod
    def is_blocked(cls, email):
        cls.objects.filter(created_at__lt=timezone.now() - cls.WINDOW).delete()
        return cls.objects.filter(email=email).count() >= cls.LIMIT
