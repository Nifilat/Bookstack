from django.contrib.auth import authenticate, login, logout
from django.middleware.csrf import get_token
from django.views.decorators.cache import never_cache
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .models import LoginAttempt
from .serializers import AccountSerializer, LoginSerializer, SignupSerializer


def account_response(request, status=200):
    get_token(request)  # sets the cookie the site copies into its X-CSRFToken header
    user = request.user
    return Response({'account': AccountSerializer(user).data if user.is_authenticated else None}, status)


@never_cache
@api_view(['GET'])
@permission_classes([AllowAny])
def current_account(request):
    return account_response(request)


@never_cache
@api_view(['POST'])
@permission_classes([AllowAny])
def sign_up(request):
    serializer = SignupSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    login(request, serializer.save())
    return account_response(request, status=201)


@never_cache
@api_view(['POST'])
@permission_classes([AllowAny])
def log_in(request):
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    email = serializer.validated_data['email']

    if LoginAttempt.is_blocked(email):
        return Response({'detail': 'Too many attempts. Please try again in 15 minutes.'}, 429)

    user = authenticate(request, username=email, password=serializer.validated_data['password'])
    if user is None:
        LoginAttempt.objects.create(email=email)
        return Response({'detail': 'That email and password don’t match.'}, 400)

    LoginAttempt.objects.filter(email=email).delete()
    login(request, user)
    return account_response(request)


@never_cache
@api_view(['POST'])
@permission_classes([AllowAny])
def log_out(request):
    logout(request)
    return Response(status=204)
