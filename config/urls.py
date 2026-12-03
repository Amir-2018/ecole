from django.contrib import admin
from django.urls import include, path
from app.views.user_view import (
    login_page,
    logout_page,
    register_page,
    school_create_page,
    school_delete_page,
    school_document_download_page,
    school_document_upload_page,
    school_update_page,
    schools_page,
    uploaded_image_page,
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', login_page, name='web_home'),
    path('login/', login_page, name='web_login'),
    path('register/', register_page, name='web_register'),
    path('schools/', schools_page, name='web_schools'),
    path('schools/new/', school_create_page, name='school_create'),
    path('schools/<int:school_id>/edit/', school_update_page, name='school_update'),
    path('schools/<int:school_id>/delete/', school_delete_page, name='school_delete'),
    path('schools/<int:school_id>/documents/upload/', school_document_upload_page, name='school_document_upload'),
    path('school-documents/<int:document_id>/download/', school_document_download_page, name='school_document_download'),
    path('media/<path:image_path>', uploaded_image_page, name='uploaded_image'),
    path('logout/', logout_page, name='web_logout'),
    path('api/', include('app.urls')),
]