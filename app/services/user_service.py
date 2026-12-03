
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.exceptions import TokenError

from app.models import User
from app.interfaces.user_interface import UserInterface


class UserService(UserInterface):

    @staticmethod
    def register(data):
        return User.objects.create_user(
            username=data["username"],
            name=data["name"],
            lastname=data["lastname"],
            email=data["email"],
            password=data["password"],
            role="user"
        )

    def login(self, username, password):

        user = authenticate(
            username=username,
            password=password
        )

        if user is None:
            raise AuthenticationFailed(
                "Username ou mot de passe incorrect"
            )

        refresh = RefreshToken.for_user(user)

        refresh['role'] = user.role

        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': user
        }

    def logout(self, refresh_token):

        try:
            token = RefreshToken(refresh_token)
            token.blacklist()

            return {"message": "Déconnexion réussie"}

        except TokenError:
            raise AuthenticationFailed(
                "Token invalide ou déjà expiré"
            )

    def get_user(self, user_id):

        try:
            return User.objects.get(id=user_id)

        except User.DoesNotExist:
            return None
