
from abc import ABC, abstractmethod


class UserInterface(ABC):

    @abstractmethod
    def register(self, data):
        pass

    @abstractmethod
    def login(self, username, password):
        pass

    @abstractmethod
    def logout(self, refresh_token):
        pass

    @abstractmethod
    def get_user(self, user_id):
        pass
