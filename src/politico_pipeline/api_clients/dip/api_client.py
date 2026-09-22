from typing import Any, Generator
from src.politico_pipeline.config import URL_DIP, API_KEY_DIP, WAHLPERIODEN
import requests
from src.politico_pipeline.api_clients.dip.interface import DIPClientInterface

class DipClient(DIPClientInterface):
    def __init__(self) -> None:
        self.url = URL_DIP
        self.api_key = API_KEY_DIP
        self.query_params = {"format":"json","apikey":self.api_key}
        self.protocol_params = {"f.zuordnung": "BT",
            "f.wahlperiode": WAHLPERIODEN
            }
        self.person_params = {"f.wahlperiode": WAHLPERIODEN}

    def get_all_plenarprotocols(self) -> Generator[Any, Any, None]:
        cursor = None
        while True:
            cparam = {"cursor": cursor} if cursor else {}
            qparams = self.query_params | self.protocol_params |cparam

            response = requests.get(f"{self.url}/plenarprotokoll", params=qparams)
            response.raise_for_status()
            data = response.json()

            if not data.get("documents"):
                break

            for entry in data.get("documents"):
                yield entry

            cursor = data.get("cursor")
            if not cursor:
                break

    def get_plenarprotocol(self, id: int ):
        qparams = self.query_params
        response = requests.get(f"{self.url}/plenarprotokoll/{id}", params=qparams)
        response.raise_for_status()
        return response.json()
    
    def get_xml_data(self, url):
        response = requests.get(url)
        response.raise_for_status()
        return response.content

    def get_all_person(self, ):
        cursor = None
        while True:
            cparam = {"cursor": cursor} if cursor else {}
            qparams = self.query_params | self.person_params |cparam

            response = requests.get(f"{self.url}/person", params=qparams)
            response.raise_for_status()
            data = response.json()

            if not data.get("documents"):
                break

            for entry in data.get("documents"):
                yield entry

            cursor = data.get("cursor")
            if not cursor:
                break
