from typing import Generator
from config.config import URL_AW, AW_BT_PARLAMENT_PERIOD_ID, AW_API_EXTRACTION_STARTDATE
import requests
import json
import time

class AWCLient():
    def __init__(self) -> None:
        self.url = URL_AW
        
        # geht noch nicht.. API von AW hat einen Bug
        #self.qparams = {"field_legislature[entity.id]" : AW_BT_PARLAMENT_PERIOD_ID}
        self.dateparams = {"field_poll_date[gte]" : AW_API_EXTRACTION_STARTDATE}
        self.pagerlimit= {"pager_limit" : 1000}

    def get_all_polls(self):
        page = 0
        while True:
            cparam = {"page": page} 

            response = requests.get(f"{self.url}/polls", params=cparam | self.dateparams | self.pagerlimit)
            #print(response.url)

            if response.status_code == 429:
                print(f"Rate limit von {response.url} erreicht. Warte 60 Sekunden...")
                time.sleep(60)
                continue

            response.raise_for_status()
            data = response.json()

            if not data.get("data"):
                break

            for entry in data.get("data"):
                yield entry

            page += 1

    def get_poll(self, id: int ):
        response = requests.get(f"{self.url}/polls/{id}")
        response.raise_for_status()
        return response.json().get("data")
    
    def get_all_votes(self, poll_id):
        page = 0
        while True:
            cparam = {"page": page} 

            response = requests.get(f"{self.url}/votes/", params=cparam | {"poll": poll_id} | self.pagerlimit)
            print(response.url)

            if response.status_code == 429:
                print(f"Rate limit von {response.url} erreicht. Warte 60 Sekunden...")
                time.sleep(60)
                continue
            response.raise_for_status()
            data = response.json()
            if not data.get("data"):
                break
            for entry in data.get("data"):
                yield entry
            page += 1
    

    def get_all_politician(self, ids) :
        yield from self._get_request(f"politicians", self.pagerlimit | {"id[in]": f"[{','.join(map(str, ids))}]"} )

    def get_all_mandates(self) :
        yield from self._get_request("candidacies-mandates", self.pagerlimit | {"parliament_period" :AW_BT_PARLAMENT_PERIOD_ID})

    def _get_request(self, route, params):
        page = 0
        while True:
            cparam = {"page": page} 

            response = requests.get(f"{self.url}/{route}", params=cparam | params)
            #print(response.url)

            if response.status_code == 429:
                print(f"Rate limit von {response.url} erreicht. Warte 60 Sekunden...")
                time.sleep(60)
                continue

            response.raise_for_status()
            data = response.json()

            if not data.get("data"):
                break

            rdata = data.get("data")
            if isinstance(rdata, list):
                for entry in rdata:
                    yield entry
            else:
                return rdata

            page += 1
