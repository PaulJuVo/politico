from abc import ABC, abstractmethod
from typing import Generator

class DataLakeInterface(ABC):
    @abstractmethod
    def write(self, path: str, data) -> None:
        pass
    @abstractmethod
    def append(self, path:str, data, offset):
        pass
    @abstractmethod
    def delete(self, path: str):
        pass
    @abstractmethod
    def exists(self, path:str):
        pass
    @abstractmethod
    def read(self, path:str):
        pass
    @abstractmethod
    def read_to_stream(self, path:str) :
        pass
    @abstractmethod
    def read_stream(self, path:str) -> Generator:
        pass
    @abstractmethod
    def read_jsonl(self, path:str) -> Generator:
        pass

