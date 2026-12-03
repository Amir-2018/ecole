from django import forms
from django.core.exceptions import ValidationError

from app.models import School, SchoolDocument


class SchoolForm(forms.ModelForm):
    class Meta:
        model = School
        fields = ["name", "address", "city", "level", "student_count", "image"]
        labels = {
            "name": "Nom de l'école",
            "address": "Adresse",
            "city": "Ville",
            "level": "Niveau scolaire",
            "student_count": "Nombre d'élèves",
            "image": "Photo de l'école (JPG, PNG ou WEBP, 5 Mo maximum)",
        }
        widgets = {
            "image": forms.ClearableFileInput(
                attrs={"accept": "image/jpeg,image/png,image/webp"}
            ),
        }


class SchoolDocumentForm(forms.ModelForm):
    class Meta:
        model = SchoolDocument
        fields = ["title", "file"]
        labels = {
            "title": "Titre du document",
            "file": "Fichier (PDF, PNG ou JPG, 10 Mo maximum)",
        }

    def clean_file(self):
        uploaded_file = self.cleaned_data["file"]
        if uploaded_file.size > 10 * 1024 * 1024:
            raise ValidationError("Le fichier ne doit pas dépasser 10 Mo.")
        return uploaded_file
