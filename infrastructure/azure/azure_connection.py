from azure.identity import DefaultAzureCredential
from azure.storage.filedatalake import DataLakeServiceClient
import config.config as config

class AzureConnection:
    def __init__(self) -> None:
        self.connected = False

    def get_service_client_token_credential(self) -> DataLakeServiceClient:
        account_url = f"https://{config.AZURE_ACC_NAME}.dfs.core.windows.net"
        token_credential = DefaultAzureCredential()

        service_client = DataLakeServiceClient(account_url, credential=token_credential)

        return service_client
    
    

