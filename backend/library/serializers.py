from rest_framework import serializers

from books.serializers import BookSerializer

from .models import SavedBook


class SavedBookSerializer(serializers.ModelSerializer):
    class Meta:
        model = SavedBook
        fields = ['status', 'rating']


class ListedBookSerializer(BookSerializer):
    class Meta(BookSerializer.Meta):
        fields = ['id', 'title', 'author', 'cover_image', 'rating']


class ShelvedBookSerializer(ListedBookSerializer):
    class Meta(ListedBookSerializer.Meta):
        fields = [*ListedBookSerializer.Meta.fields, 'genres']


class SavedBookWithDetailsSerializer(SavedBookSerializer):
    book = ShelvedBookSerializer()

    class Meta(SavedBookSerializer.Meta):
        fields = ['status', 'rating', 'book']
