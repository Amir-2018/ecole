from django.contrib import admin
from django.urls import include, path
from app.views.user_view import login_page, logout_page, register_page, uploaded_image_page

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('app.routes.school_routes')),
    path('', login_page, name='web_home'),
    path('login/', login_page, name='web_login'),
    path('register/', register_page, name='web_register'),
    path('media/<path:image_path>', uploaded_image_page, name='uploaded_image'),
    path('logout/', logout_page, name='web_logout'),
    path('api/', include('app.urls')),
]