from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from books.models import Book

from .models import SavedBook
from .recommendations import recommend
from .serializers import ListedBookSerializer, SavedBookSerializer, SavedBookWithDetailsSerializer


@method_decorator(never_cache, name='dispatch')
class MyBooksView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        saved = request.user.saved_books.select_related('book').prefetch_related(
            'book__credits__author', 'book__genres'
        )
        return Response(SavedBookWithDetailsSerializer(saved, many=True).data)


@method_decorator(never_cache, name='dispatch')
class MyBookView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, book_id):
        saved = request.user.saved_books.filter(book_id=book_id).first()
        return Response({'saved': SavedBookSerializer(saved).data if saved else None})

    def put(self, request, book_id):
        """Saves the book, or changes the details that were sent."""
        book = get_object_or_404(Book, pk=book_id)
        exists = request.user.saved_books.filter(book=book).exists()
        serializer = SavedBookSerializer(data=request.data, partial=exists)
        serializer.is_valid(raise_exception=True)
        saved, _ = SavedBook.objects.update_or_create(
            user=request.user, book=book, defaults=serializer.validated_data
        )
        return Response({'saved': SavedBookSerializer(saved).data})

    def delete(self, request, book_id):
        request.user.saved_books.filter(book_id=book_id).delete()
        return Response(status=204)


@method_decorator(never_cache, name='dispatch')
class RecommendationsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response([
            {'book': ListedBookSerializer(book).data, 'because': because.title}
            for book, because in recommend(request.user)
        ])
