from django.db import migrations
from django.utils.text import slugify


def copy_forward(apps, schema_editor):
    Book = apps.get_model('books', 'Book')
    Author = apps.get_model('books', 'Author')
    Genre = apps.get_model('books', 'Genre')
    Credit = apps.get_model('books', 'Credit')

    for book in Book.objects.all():
        author, _ = Author.objects.get_or_create(
            slug=slugify(book.author, allow_unicode=True), defaults={'name': book.author}
        )
        Credit.objects.get_or_create(book=book, author=author)
        genre, _ = Genre.objects.get_or_create(slug=slugify(book.genre), defaults={'name': book.genre})
        book.genres.add(genre)


def copy_back(apps, schema_editor):
    Book = apps.get_model('books', 'Book')
    for book in Book.objects.all():
        credit = book.credits.order_by('position').first()
        genre = book.genres.order_by('name').first()
        book.author = credit.author.name if credit else ''
        book.genre = genre.name if genre else ''
        book.save(update_fields=['author', 'genre'])


class Migration(migrations.Migration):

    dependencies = [('books', '0004_authors_genres_and_details')]

    operations = [migrations.RunPython(copy_forward, copy_back)]
