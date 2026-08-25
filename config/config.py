import os
from enum import Enum
from dotenv import load_dotenv
load_dotenv(".env.dev")




API_KEY_DIP = os.environ["API_KEY_DIP"]

URL_DIP = "https://search.dip.bundestag.de/api/v1/"

URL_AW = "https://www.abgeordnetenwatch.de/api/v2/"
AW_BT_PARLAMENT_PERIOD_ID = 161
AW_API_EXTRACTION_STARTDATE = "2026-01-01"

AZURE_ACC_NAME=os.environ["AZURE_STORRAGE_ACCOUNT_NAME"]

WAHLPERIODEN = [21]


class AzureContainer(Enum):
    POLITICO_CONTAINER = "politico-container"

