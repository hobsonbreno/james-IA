from abc import ABC, abstractmethod
from typing import List, Optional
from src.domain.entities.models import User, Message

class UserRepository(ABC):
    @abstractmethod
    def save(self, user: User) -> str:
        pass

    @abstractmethod
    def find_all(self) -> List[User]:
        pass

    @abstractmethod
    def find_by_name(self, name: str) -> Optional[User]:
        pass

class ChatRepository(ABC):
    @abstractmethod
    def save_message(self, message: Message) -> None:
        pass

    @abstractmethod
    def get_history(self, user_id: str, limit: int = 10) -> List[Message]:
        pass
