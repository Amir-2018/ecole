from django.urls import path

from app.views.school_view import (
    school_create_page,
    school_delete_page,
    school_document_download_page,
    school_document_upload_page,
    school_management_page,
    school_update_page,
    schools_page,
)


urlpatterns = [
    path("schools/", schools_page, name="web_schools"),
    path("schools/manage/", school_management_page, name="school_management"),
    path("schools/new/", school_create_page, name="school_create"),
    path("schools/<int:school_id>/edit/", school_update_page, name="school_update"),
    path("schools/<int:school_id>/delete/", school_delete_page, name="school_delete"),
    path(
        "schools/<int:school_id>/documents/upload/",
        school_document_upload_page,
        name="school_document_upload",
    ),
    path(
        "school-documents/<int:document_id>/download/",
        school_document_download_page,
        name="school_document_download",
    ),
]
