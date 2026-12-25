from rest_framework import serializers

from .models import Author, Book


class AuthorSerializer(serializers.ModelSerializer):
    book_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Author
        fields = ['name', 'slug', 'book_count']


class BookSerializer(serializers.ModelSerializer):
    author = serializers.SerializerMethodField()
    genre = serializers.SerializerMethodField()
    genres = serializers.SlugRelatedField(slug_field='name', many=True, read_only=True)

    class Meta:
        model = Book
        fields = [
            'id', 'title', 'author', 'genre', 'genres', 'description',
            'cover_image', 'rating', 'published_year', 'pages',
        ]

    def get_author(self, book):
        return ', '.join(credit.author.name for credit in book.credits.all())

    def get_genre(self, book):
        genres = book.genres.all()
        return genres[0].name if genres else ''
