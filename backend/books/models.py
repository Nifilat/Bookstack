from django.db import models


class Author(models.Model):
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, allow_unicode=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Genre(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Book(models.Model):
    title = models.CharField(max_length=255)
    authors = models.ManyToManyField(Author, through='Credit', related_name='books')
    genres = models.ManyToManyField(Genre, related_name='books')
    description = models.TextField()
    cover_image = models.URLField()
    rating = models.DecimalField(max_digits=3, decimal_places=2)
    published_year = models.PositiveSmallIntegerField(null=True, blank=True)
    pages = models.PositiveIntegerField(null=True, blank=True)
    # How many Open Library readers have shelved the book; used to put popular books first
    readers = models.PositiveIntegerField(default=0)
    open_library_id = models.CharField(max_length=20, unique=True, null=True, blank=True)

    class Meta:
        # id breaks ties, so pages never repeat a book
        ordering = ['-readers', 'id']

    def __str__(self):
        return self.title


class Credit(models.Model):
    """Links a book to an author, keeping the order the authors are named in."""

    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='credits')
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name='credits')
    position = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['position']
        constraints = [
            models.UniqueConstraint(fields=['book', 'author'], name='one_credit_per_author'),
        ]

    def __str__(self):
        return f'{self.author} on {self.book}'
