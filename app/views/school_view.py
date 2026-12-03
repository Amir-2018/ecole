from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import FileResponse, Http404, JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from app.forms import SchoolDocumentForm, SchoolForm
from app.services.school_service import SchoolService


school_service = SchoolService()


def _is_modal_request(request):
    return request.headers.get("X-Requested-With") == "XMLHttpRequest"


def _render_school_form(request, form, page_title, submit_label):
    template = (
        "app/partials/school_form_fields.html"
        if _is_modal_request(request)
        else "app/school_form.html"
    )
    status_code = (
        422
        if _is_modal_request(request) and request.method == "POST"
        else 200
    )
    return render(request, template, {
        "form": form,
        "form_action": request.path,
        "page_title": page_title,
        "submit_label": submit_label,
    }, status=status_code)


def admin_required(view_func):
    @wraps(view_func)
    @login_required(login_url="web_login")
    def wrapped_view(request, *args, **kwargs):
        if request.user.role != "admin":
            raise PermissionDenied
        return view_func(request, *args, **kwargs)

    return wrapped_view


@login_required(login_url="web_login")
def schools_page(request):
    return render(request, "app/schools.html", {
        "schools": school_service.get_schools(),
        "can_manage_schools": request.user.role == "admin",
        "management_mode": False,
    })


@admin_required
def school_management_page(request):
    return render(request, "app/schools.html", {
        "schools": school_service.get_schools(),
        "can_manage_schools": True,
        "management_mode": True,
    })


@admin_required
@require_http_methods(["GET", "POST"])
def school_create_page(request):
    form = SchoolForm(
        request.POST if request.method == "POST" else None,
        request.FILES if request.method == "POST" else None,
    )
    if request.method == "POST" and form.is_valid():
        school_service.create_school(form.save(commit=False))
        messages.success(request, "L'école a été ajoutée.")
        if _is_modal_request(request):
            return JsonResponse({"success": True})
        return redirect("web_schools")

    return _render_school_form(
        request,
        form,
        "Ajouter une école",
        "Ajouter l'école",
    )


@admin_required
@require_http_methods(["GET", "POST"])
def school_update_page(request, school_id):
    school = school_service.get_school(school_id)
    if school is None:
        raise Http404

    form = SchoolForm(
        request.POST if request.method == "POST" else None,
        request.FILES if request.method == "POST" else None,
        instance=school,
    )
    if request.method == "POST" and form.is_valid():
        school_service.update_school(form.save(commit=False))
        messages.success(request, "L'école a été modifiée.")
        if _is_modal_request(request):
            return JsonResponse({"success": True})
        return redirect("web_schools")

    return _render_school_form(
        request,
        form,
        "Modifier une école",
        "Enregistrer les modifications",
    )


@admin_required
@require_POST
def school_delete_page(request, school_id):
    school = school_service.get_school(school_id)
    if school is None:
        raise Http404

    school_service.delete_school(school)
    messages.success(request, "L'école a été supprimée.")
    return redirect("web_schools")


@admin_required
def school_document_upload_page(request, school_id):
    school = school_service.get_school(school_id)
    if school is None:
        raise Http404

    form = SchoolDocumentForm(
        request.POST if request.method == "POST" else None,
        request.FILES if request.method == "POST" else None,
    )
    if request.method == "POST" and form.is_valid():
        document = form.save(commit=False)
        document.school = school
        school_service.create_document(document)
        messages.success(request, "Le document a été ajouté.")
        return redirect("web_schools")

    return render(request, "app/school_document_form.html", {
        "form": form,
        "school": school,
    })


@login_required(login_url="web_login")
def school_document_download_page(request, document_id):
    document = school_service.get_document(document_id)
    if document is None:
        raise Http404

    return FileResponse(
        document.file.open("rb"),
        as_attachment=True,
        filename=document.file.name.rsplit("/", 1)[-1],
    )
