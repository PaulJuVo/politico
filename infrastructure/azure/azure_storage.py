from typing import Generator
from domain.repositories.datalake_interface import DataLakeInterface
from infrastructure.azure.azure_connection import AzureConnection
from config.config import AzureContainer
import os
import tempfile
import json


class AzureDataLakeStorage(DataLakeInterface):
    def __init__(self) -> None:
        super().__init__()
        self.connection = AzureConnection()
        self.service_client = self.connection.get_service_client_token_credential()
        self.container_client = self.service_client.\
            get_file_system_client(AzureContainer.POLITICO_CONTAINER.value)

    def _ensure_directories(self, path: str) -> None:
        parts = path.split("/")[:-1]
        current_path = ""
        for part in parts:
            current_path = (
                f"{current_path}/{part}"
                if current_path
                else part
            )
            directory = self.container_client.get_directory_client(
                current_path
            )
            if not directory.exists():
                directory.create_directory()

    def write(self, path: str, data) -> None:
        self._ensure_directories(path)
        file = self.container_client.get_file_client(path)
        file.upload_data(data, overwrite=True)

    def append(self, path:str, data, offset):
        self._ensure_directories(path)
        file = self.container_client.get_file_client(path)
        if not file.exists():
            file.create_file()
        file.append_data(data, offset)
        file.flush_data(offset + len(data))

    def delete(self, path: str):
        file = self.container_client.get_file_client(path)
        if file.exists():
            file.delete_file()

    def exists(self, path:str):
        file = self.container_client.get_file_client(path)
        return file.exists()
    
    def read(self, path:str):
        file = self.container_client.get_file_client(path)
        if file.exists():
            return file.download_file().readall()
    
    def read_to_stream(self, path:str) :
        pass

    def read_stream(self, path:str) -> Generator:
        file = self.container_client.get_file_client(path)
        if file.exists():
            yield from file.download_file().chunks()

    def read_jsonl(self, path:str) -> Generator:
        buffer = b""

        for chunk in self.read_stream(path):
            buffer += chunk

            lines = buffer.split(b"\n")
            buffer = lines.pop()

            for line in lines:
                if line:
                    yield json.loads(line)

        if buffer:
            yield json.loads(buffer)