from typing import Generator
from politico_pipeline.storage.datalake_interface import DataLakeInterface
from politico_pipeline.config import AzureContainer, AZURE_ACC_NAME
import io
import pandas as pd
import json
from azure.identity import DefaultAzureCredential
from azure.storage.filedatalake import DataLakeServiceClient

class AzureDataLakeStorage(DataLakeInterface):
    def __init__(self) -> None:
        super().__init__()
        self.service_client = self._get_service_client_token_credential()
        self.container_client = self.service_client.\
            get_file_system_client(AzureContainer.POLITICO_CONTAINER.value)
    
    def _get_service_client_token_credential(self) -> DataLakeServiceClient:
        account_url = f"https://{AZURE_ACC_NAME}.dfs.core.windows.net"
        token_credential = DefaultAzureCredential()

        service_client = DataLakeServiceClient(account_url, credential=token_credential)

        return service_client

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
    
    def read(self, path:str) -> bytes:
        file = self.container_client.get_file_client(path)
        if not file.exists():
            raise FileNotFoundError(f"Path does not exist in ADLS: {path}")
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

    def write_parquet(self, path: str, df: pd.DataFrame) -> None:
        buffer = io.BytesIO()
        df.to_parquet(buffer, engine="pyarrow", index=False)
        buffer.seek(0)
        self.write(path, buffer.getvalue())

    def read_parquet(self, path: str) -> pd.DataFrame:
        raw_bytes = self.read(path)
        return pd.read_parquet(io.BytesIO(raw_bytes), engine="pyarrow")
    
    def write_csv(self, path: str, df: pd.DataFrame) -> None:
        self.write(path, df.to_csv(index=False))