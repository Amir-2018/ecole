from app.interfaces.school_interface import SchoolInterface
from app.models import School, SchoolDocument


class SchoolService(SchoolInterface):

    def get_schools(self):
        return School.objects.prefetch_related("documents")

    def get_school(self, school_id):
        return School.objects.filter(pk=school_id).first()

    def create_school(self, school):
        school.save()
        return school

    def update_school(self, school):
        school.save()
        return school

    def delete_school(self, school):
        school.delete()

    def create_document(self, document):
        document.save()
        return document

    def get_document(self, document_id):
        return SchoolDocument.objects.filter(pk=document_id).first()
