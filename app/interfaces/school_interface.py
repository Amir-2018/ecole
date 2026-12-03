from abc import ABC, abstractmethod


class SchoolInterface(ABC):

    @abstractmethod
    def get_schools(self):
        pass

    @abstractmethod
    def get_school(self, school_id):
        pass

    @abstractmethod
    def create_school(self, school):
        pass

    @abstractmethod
    def update_school(self, school):
        pass

    @abstractmethod
    def delete_school(self, school):
        pass

    @abstractmethod
    def create_document(self, document):
        pass

    @abstractmethod
    def get_document(self, document_id):
        pass
