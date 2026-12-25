from django.http import JsonResponse
from django.urls import reverse
from django.views.decorators.http import require_safe


@require_safe
def home(request):
    """What someone sees when they open the API's own address."""
    return JsonResponse({
        'name': 'BookStack API',
        'website': 'https://bookstack-cyan.vercel.app',
        'endpoints': {
            name: request.build_absolute_uri(reverse(view))
            for name, view in (
                ('books', 'books-list'),
                ('genres', 'list-genres'),
                ('authors', 'popular-authors'),
                ('search', 'book-search'),
                ('recommendations', 'book-recommendations'),
            )
        },
    })
