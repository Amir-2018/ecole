from mimetypes import guess_type
from os.path import isfile

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.core.exceptions import SuspiciousFileOperation
from django.http import FileResponse, Http404
from django.shortcuts import redirect, render
from django.utils._os import safe_join
from django.views.decorators.http import require_http_methods
from django.views.decorators.http import require_POST
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated

from app.serializers import RegisterSerializer, UserSerializer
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
        registration_data = request.POST.copy()
        registration_data.update(request.FILES)
        serializer = RegisterSerializer(data=registration_data)
        if serializer.is_valid():
            serializer.save()
            messages.success(request, "Votre compte a été créé. Vous pouvez vous connecter.")
            return redirect("web_login")
        errors = serializer.errors

    return render(request, "app/register.html", {
        "errors": errors,
        "form_data": form_data,
    })


@require_http_methods(["GET"])
def uploaded_image_page(request, image_path):
    allowed_directories = ("profile_images/", "school_images/")
    allowed_extensions = {".jpg", ".jpeg", ".png", ".webp"}
    extension = "." + image_path.rsplit(".", 1)[-1].lower() if "." in image_path else ""
    if not image_path.startswith(allowed_directories) or extension not in allowed_extensions:
        raise Http404

    try:
        file_path = safe_join(str(settings.MEDIA_ROOT), image_path)
    except SuspiciousFileOperation as exc:
        raise Http404 from exc

    if not isfile(file_path):
        raise Http404

    return FileResponse(
        open(file_path, "rb"),
        content_type=guess_type(file_path)[0] or "application/octet-stream",
    )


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
            user = serializer.save()

            return Response({
                "message": "Compte créé avec succès",
                "user": UserSerializer(user, context={"request": request}).data,
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# CONNEXION
class LoginView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        return redirect("web_login")

    def post(self, request):
        try:
            result = UserService().login(
                request.data.get("username"),
                request.data.get("password")
            )
        except AuthenticationFailed as exc:
            return Response(
                {"detail": str(exc.detail)},
                status=status.HTTP_401_UNAUTHORIZED
            )

        if not result:
            return Response(
                {"message": "Identifiants incorrects"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        return Response({
            "refresh": result["refresh"],
            "access": result["access"],
            "user": UserSerializer(
                result["user"],
                context={"request": request},
            ).data,
        }, status=status.HTTP_200_OK)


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
            UserService().logout(refresh_token)
            return Response(
                {"message": "Déconnexion réussie"},
                status=status.HTTP_200_OK
            )
        except AuthenticationFailed:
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
            "email": request.user.email,
            "profile_image": UserSerializer(
                request.user,
                context={"request": request},
            ).data["profile_image"],
        })