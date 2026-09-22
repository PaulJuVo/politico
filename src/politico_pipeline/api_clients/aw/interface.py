from abc import ABC, abstractmethod
from typing import Generator, Any

class AWClientInterface(ABC):
    @abstractmethod
    def get_all_polls(self) -> Generator[Any, Any, None]:
        pass
    @abstractmethod    
    def get_all_votes(self, poll_id) -> Generator[Any, Any, None]:
        pass
    @abstractmethod
    def get_all_politician(self, ids) -> Generator[Any, Any, None]:
        pass
    @abstractmethod
    def get_all_mandates(self) -> Generator[Any, Any, None]:
        pass
    @abstractmethod
    def get_all_parties(self) -> Generator[Any, Any, None]:
        pass
    @abstractmethod
    def get_all_fractions(self) -> Generator[Any, Any, None]:
        pass

    
