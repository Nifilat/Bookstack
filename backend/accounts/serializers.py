from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as PasswordError
from django.db import IntegrityError, transaction
from rest_framework import serializers

User = get_user_model()


class EmailField(serializers.EmailField):
    """Emails are lowercase everywhere, so Ada@x.com and ada@x.com are one account."""

    def to_internal_value(self, data):
        return super().to_internal_value(data).lower()


class AccountSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source='first_name')

    class Meta:
        model = User
        fields = ['name', 'email', 'date_joined']


class LoginSerializer(serializers.Serializer):
    email = EmailField()
    password = serializers.CharField(trim_whitespace=False, max_length=128)


class SignupSerializer(serializers.Serializer):
    TAKEN = 'There is already an account with this email. Try logging in.'

    name = serializers.CharField(max_length=150)
    # Django keeps the email as the username, which holds 150 characters
    email = EmailField(max_length=150)
    password = serializers.CharField(trim_whitespace=False, max_length=128)

    def validate_email(self, email):
        if User.objects.filter(username=email).exists():
            raise serializers.ValidationError(self.TAKEN)
        return email

    def validate(self, data):
        user = User(username=data['email'], email=data['email'], first_name=data['name'])
        try:
            validate_password(data['password'], user)
        except PasswordError as error:
            raise serializers.ValidationError({'password': error.messages})
        return data

    def create(self, data):
        try:
            with transaction.atomic():
                return User.objects.create_user(
                    username=data['email'], email=data['email'],
                    first_name=data['name'], password=data['password'],
                )
        except IntegrityError:  # the same email signed up a moment earlier
            raise serializers.ValidationError({'email': [self.TAKEN]})
