from django.urls import path

from .views import current_account, log_in, log_out, sign_up

urlpatterns = [
    path('', current_account, name='account'),
    path('signup/', sign_up, name='sign-up'),
    path('login/', log_in, name='log-in'),
    path('logout/', log_out, name='log-out'),
]
