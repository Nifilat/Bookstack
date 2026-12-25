from django.urls import path

from .views import MyBooksView, MyBookView

urlpatterns = [
    path('', MyBooksView.as_view(), name='my-books'),
    path('<int:book_id>/', MyBookView.as_view(), name='my-book'),
]
