from abc import ABC, abstractmethod
from typing import Generator
import pandas as pd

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
    def read(self, path:str) -> bytes:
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
    @abstractmethod
    def write_parquet(self, path: str, df: pd.DataFrame) -> None:
        pass
    @abstractmethod
    def write_csv(self, path: str, df: pd.DataFrame) -> None:
        pass
    @abstractmethod
    def read_parquet(self, path: str) -> pd.DataFrame:
        pass
