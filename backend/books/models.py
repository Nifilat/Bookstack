from django.db import models

# Create your models here.

class Book(models.Model):
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    description = models.TextField()
    cover_image = models.URLField()
    rating = models.DecimalField(max_digits=3, decimal_places=2)
    genre = models.CharField(max_length=100)

    class Meta:
        # Pagination needs a fixed order; PostgreSQL doesn't guarantee one
        ordering = ['id']

    def __str__(self):
        return self.title
