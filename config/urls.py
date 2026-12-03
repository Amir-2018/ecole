from django.contrib import admin
from django.urls import path, include
from app.views.user_view import (
    login_page,
    logout_page,
    register_page,
    schools_page,
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', login_page, name='web_home'),
    path('login/', login_page, name='web_login'),
    path('register/', register_page, name='web_register'),
    path('schools/', schools_page, name='web_schools'),
    path('logout/', logout_page, name='web_logout'),
    path('api/', include('app.urls')),
]