from django import forms

from app.models import School


class SchoolForm(forms.ModelForm):
    class Meta:
        model = School
        fields = ["name", "city", "level"]
        labels = {
            "name": "Nom de l'école",
            "city": "Ville",
            "level": "Niveau scolaire",
        }
