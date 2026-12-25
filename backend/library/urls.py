from django.urls import path

from .views import MyBooksView, MyBookView, RecommendationsView

urlpatterns = [
    path('', MyBooksView.as_view(), name='my-books'),
    path('recommendations/', RecommendationsView.as_view(), name='my-recommendations'),
    path('<int:book_id>/', MyBookView.as_view(), name='my-book'),
]
