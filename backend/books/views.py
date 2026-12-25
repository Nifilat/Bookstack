from django.db.models import Count, Q, Sum
from django.utils.text import slugify
from rest_framework import viewsets
from rest_framework.decorators import api_view
from rest_framework.filters import SearchFilter
from rest_framework.response import Response

from .models import Author, Book, Genre
from .serializers import AuthorSerializer, BookSerializer

SEARCH_LIMIT = 48
POPULAR_AUTHORS_LIMIT = 48


def books_with_details():
    return Book.objects.prefetch_related('credits__author', 'genres')


class BookViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = BookSerializer
    filter_backends = [SearchFilter]
    search_fields = ['title', 'authors__name', 'description']

    def get_queryset(self):
        books = books_with_details()
        # slugify lets callers pass "Graphic Novels" or "graphic-novels"
        if genre := self.request.query_params.get('genre'):
            books = books.filter(genres__slug=slugify(genre))
        if author := self.request.query_params.get('author'):
            books = books.filter(authors__slug=slugify(author, allow_unicode=True))
        return books


@api_view(['GET'])
def recommended_books(request):
    books = books_with_details().order_by('?')[:6]  # Return 6 random books
    return Response(BookSerializer(books, many=True).data)


@api_view(['GET'])
def search_books(request):
    query = request.GET.get('q', '').strip()
    if not query:
        return Response([])

    matches = Book.objects.filter(
        Q(title__icontains=query)
        | Q(authors__name__icontains=query)
        | Q(description__icontains=query)
    ).values('id')
    books = books_with_details().filter(id__in=matches)[:SEARCH_LIMIT]
    return Response(BookSerializer(books, many=True).data)


@api_view(['GET'])
def list_genres(request):
    return Response(Genre.objects.filter(books__isnull=False).distinct().values_list('name', flat=True))


@api_view(['GET'])
def popular_authors(request):
    authors = (
        Author.objects.annotate(book_count=Count('books'), reader_count=Sum('books__readers'))
        .filter(book_count__gt=0)
        .order_by('-reader_count', 'name')[:POPULAR_AUTHORS_LIMIT]
    )
    return Response(AuthorSerializer(authors, many=True).data)
