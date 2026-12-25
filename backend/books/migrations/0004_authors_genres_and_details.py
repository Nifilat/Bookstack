import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [('books', '0003_book_ordering')]

    operations = [
        migrations.CreateModel(
            name='Author',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=255)),
                ('slug', models.SlugField(allow_unicode=True, max_length=255, unique=True)),
            ],
            options={'ordering': ['name']},
        ),
        migrations.CreateModel(
            name='Genre',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100, unique=True)),
                ('slug', models.SlugField(max_length=100, unique=True)),
            ],
            options={'ordering': ['name']},
        ),
        migrations.CreateModel(
            name='Credit',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('position', models.PositiveSmallIntegerField(default=0)),
                ('author', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='credits', to='books.author')),
                ('book', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='credits', to='books.book')),
            ],
            options={'ordering': ['position']},
        ),
        migrations.AddConstraint(
            model_name='credit',
            constraint=models.UniqueConstraint(fields=('book', 'author'), name='one_credit_per_author'),
        ),
        migrations.AddField('book', 'authors', models.ManyToManyField(related_name='books', through='books.Credit', to='books.author')),
        migrations.AddField('book', 'genres', models.ManyToManyField(related_name='books', to='books.genre')),
        migrations.AddField('book', 'published_year', models.PositiveSmallIntegerField(blank=True, null=True)),
        migrations.AddField('book', 'pages', models.PositiveIntegerField(blank=True, null=True)),
        migrations.AddField('book', 'readers', models.PositiveIntegerField(default=0)),
        migrations.AddField('book', 'open_library_id', models.CharField(blank=True, max_length=20, null=True, unique=True)),
        migrations.AlterModelOptions('book', {'ordering': ['-readers', 'id']}),
    ]
