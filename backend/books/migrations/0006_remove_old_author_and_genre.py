from django.db import migrations, models


class Migration(migrations.Migration):
    """Run after the release that stops reading these columns is live."""

    dependencies = [('books', '0005_copy_authors_and_genres')]

    operations = [
        # Defaults make this reversible when there are already books
        migrations.AlterField('book', 'author', models.CharField(default='', max_length=255)),
        migrations.AlterField('book', 'genre', models.CharField(default='', max_length=100)),
        migrations.RemoveField('book', 'author'),
        migrations.RemoveField('book', 'genre'),
    ]
