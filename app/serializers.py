
from django.contrib.auth.password_validation import validate_password as django_validate_password
from rest_framework import serializers
from app.models import User


class RegisterSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    def validate_password(self, value):
        django_validate_password(value)
        return value

    class Meta:
        model = User
        fields = [
            "username",
            "name",
            "lastname",
            "email",
            "password",
            "profile_image",
        ]

    def create(self, validated_data):
        password = validated_data.pop('password')

        return User.objects.create_user(
            password=password,
            role='user',
            **validated_data
        )


class UserSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'name',
            'lastname',
            'email',
            'role',
            'profile_image',
        ]
