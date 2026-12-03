from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated

from app.serializers import RegisterSerializer
from app.services.user_service import UserService


def login_page(request):
    if request.user.is_authenticated:
        return redirect("web_schools")

    if request.method == "POST":
        user = authenticate(
            request,
            username=request.POST.get("username"),
            password=request.POST.get("password"),
        )
        if user is not None:
            login(request, user)
            return redirect("web_schools")

        messages.error(request, "Nom d'utilisateur ou mot de passe incorrect.")

    return render(request, "app/login.html")


def register_page(request):
    if request.user.is_authenticated:
        return redirect("web_schools")

    errors = None
    form_data = {}
    if request.method == "POST":
        form_data = request.POST
        serializer = RegisterSerializer(data=request.POST)
        if serializer.is_valid():
            serializer.save()
            messages.success(request, "Votre compte a été créé. Vous pouvez vous connecter.")
            return redirect("web_login")
        errors = serializer.errors

    return render(request, "app/register.html", {
        "errors": errors,
        "form_data": form_data,
    })


@login_required(login_url="web_login")
def schools_page(request):
    schools = [
        {"name": "École Les Petits Explorateurs", "city": "Tunis", "level": "Maternelle et primaire"},
        {"name": "Institut Al Amal", "city": "Sfax", "level": "Primaire et collège"},
        {"name": "École Nouvelle Génération", "city": "Sousse", "level": "Maternelle et primaire"},
        {"name": "Lycée Ibn Khaldoun", "city": "Tunis", "level": "Collège et lycée"},
        {"name": "École des Oliviers", "city": "Nabeul", "level": "Primaire et collège"},
        {"name": "Collège Horizon", "city": "Monastir", "level": "Collège et lycée"},
    ]
    return render(request, "app/schools.html", {"schools": schools})


@require_POST
def logout_page(request):
    logout(request)
    messages.success(request, "Vous êtes déconnecté.")
    return redirect("web_login")


# INSCRIPTION
class RegisterView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        return redirect("web_register")

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)

        if serializer.is_valid():
            user = UserService.register(serializer.validated_data)

            return Response({
                "message": "Compte créé avec succès",
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "role": user.role
                }
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# CONNEXION
class LoginView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        return redirect("web_login")

    def post(self, request):
        result = UserService.login(
            request.data.get("username"),
            request.data.get("password")
        )

        if not result:
            return Response(
                {"message": "Identifiants incorrects"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        return Response(result, status=status.HTTP_200_OK)


# DECONNEXION
class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")

        if not refresh_token:
            return Response(
                {"message": "Refresh token obligatoire"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            UserService.logout(refresh_token)
            return Response(
                {"message": "Déconnexion réussie"},
                status=status.HTTP_200_OK
            )
        except Exception:
            return Response(
                {"message": "Token invalide"},
                status=status.HTTP_400_BAD_REQUEST
            )


# PROFIL
class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            "message": f"Hello {request.user.role}",
            "username": request.user.username,
            "email": request.user.email
        })