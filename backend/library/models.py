from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from books.models import Book


class SavedBook(models.Model):
    """A book on a reader's own list."""

    class Status(models.TextChoices):
        WANT_TO_READ = 'want_to_read', 'Want to read'
        READING = 'reading', 'Reading'
        FINISHED = 'finished', 'Finished'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='saved_books')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='saves')
    status = models.CharField(max_length=20, choices=Status)
    rating = models.PositiveSmallIntegerField(
        null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at', '-id']
        constraints = [
            models.UniqueConstraint(fields=['user', 'book'], name='book_saved_once_per_reader'),
        ]

    def __str__(self):
        return f'{self.book} ({self.get_status_display()})'
