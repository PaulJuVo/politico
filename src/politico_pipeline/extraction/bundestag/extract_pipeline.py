from src.politico_pipeline.storage.datalake_interface import DataLakeInterface
from src.politico_pipeline.api_clients.dip.interface import DIPClientInterface
from typing import DefaultDict
import os
import json
from lxml import etree

class ExtractPipeline():
    def __init__(self, storage : DataLakeInterface, api_client: DIPClientInterface ) -> None:
        self.storage = storage
        self.api_client = api_client
        self.mode = os.environ["DEV_MODE"]

    def run_person_pipeline(self):
        records : list[dict] = []
        for each in self.api_client.get_all_person():
            extracted_data = self._extract_persondata(each)
            records.append(extracted_data)

        self.storage.write(f"{self.mode}/raw/bundestag/api/person.json", self._to_json(records))

    def run_plenarprotocol_pipeline(self):
        
        records : list[dict] = []
        for each in self.api_client.get_all_plenarprotocols():
            extracted_data = self._extract_plenarprotocol(each)
            extracted_data["redner_ids"] = self._extract_xml_talker(extracted_data["xml_url"])
            records.append(extracted_data)

        self.storage.write(f"{self.mode}/raw/bundestag/api/plenarprotocol.json", self._to_json(records))

    def _extract_xml_talker(self, xml_url):
        data_bytes = self.api_client.get_xml_data(xml_url)
        parser = etree.XMLParser(ns_clean=True)
        tree = etree.fromstring(data_bytes, parser)
        rednerliste = tree.find("rednerliste")

        redner_ids = [
            redner.get("id")
            for redner in rednerliste.findall("redner")
        ]
        return redner_ids
        

    def _extract_plenarprotocol(self, data):
        record = DefaultDict()
        record["date"] = data.get("datum")
        record["dokumentnummer"] = data.get("dokumentnummer")
        record["xml_url"] = data.get("fundstelle", {}).get("xml_url")
        record["dip_doc_id"] = data.get("id")
        record["titel"] = data.get("titel")
        record["wahlperiode"] = data.get("wahlperiode")
        return record


    def _extract_persondata(self, data):
        record = DefaultDict()
        record["person_id"] = data.get("id")
        record["funktionszusatz"] = data.get("funktionszusatz")
        record["funktion"] = data.get("funktion")
        record["nachname"] = (
            (data.get("namenszusatz") or "")
            + (data.get("nachname") or "")
        )
        record["vorname"] = data.get("vorname")
        record["wahlperiode"] = data.get("wahlperiode")
        record["fraktion"] = data.get("fraktion")
        record["wahlkreiszusatz"] = data.get("wahlkreiszusatz")
        record["ressort"] = data.get("ressort")
        record["fraktion"] = data.get("fraktion")

        return record
    
    def _to_json(self, data): return json.dumps(data, indent=4).encode("utf-8")




