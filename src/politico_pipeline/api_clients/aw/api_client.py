from typing import Generator
from src.politico_pipeline.config import URL_AW, AW_BT_PARLAMENT_PERIOD_ID, AW_API_EXTRACTION_STARTDATE
import requests
import time
from src.politico_pipeline.api_clients.aw.interface import AWClientInterface

class AWCLient(AWClientInterface):
    def __init__(self) -> None:
        self.url = URL_AW
        
        # geht noch nicht.. API von AW hat einen Bug
        #self.qparams = {"field_legislature[entity.id]" : AW_BT_PARLAMENT_PERIOD_ID}
        self.dateparams = {"field_poll_date[gte]" : AW_API_EXTRACTION_STARTDATE}
        self.pagerlimit= {"pager_limit" : 1000}

    def get_all_polls(self):
        yield from self._get_request(f"polls", self.dateparams | self.pagerlimit | {"field_legislature" : AW_BT_PARLAMENT_PERIOD_ID})
    
    def get_all_votes(self, poll_id):
        yield from self._get_request(f"votes", {"poll": poll_id} | self.pagerlimit )
    

    def get_all_politician(self, ids) :
        yield from self._get_request(f"politicians", self.pagerlimit | {"id[in]": f"[{','.join(map(str, ids))}]"} )

    def get_all_mandates(self) :
        yield from self._get_request("candidacies-mandates", self.pagerlimit | {"parliament_period" :AW_BT_PARLAMENT_PERIOD_ID})

    def get_all_parties(self):
        yield from self._get_request(f"parties", self.pagerlimit )

    def get_all_fractions(self):
        yield from self._get_request("fractions", self.pagerlimit | {"legislature" :AW_BT_PARLAMENT_PERIOD_ID})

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
            for entry in rdata:
                    yield entry

            page += 1
