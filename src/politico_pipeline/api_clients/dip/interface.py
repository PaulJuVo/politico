from abc import ABC, abstractmethod
from typing import Generator, Any

class DIPClientInterface(ABC):
    @abstractmethod
    def get_all_plenarprotocols(self) -> Generator[Any, Any, None]:
        pass
    @abstractmethod
    def get_plenarprotocol(self, id: int ):
        pass
    @abstractmethod
    def get_xml_data(self, url)-> bytes:
        pass
    @abstractmethod
    def get_all_person(self, )-> Generator[Any, Any, None]:
        pass