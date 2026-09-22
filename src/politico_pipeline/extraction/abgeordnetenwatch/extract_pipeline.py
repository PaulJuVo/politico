from src.politico_pipeline.storage.datalake_interface import DataLakeInterface
from src.politico_pipeline.api_clients.aw.interface import AWClientInterface
from typing import DefaultDict
import os
import json

class ExtractPipeline():
    def __init__(self, storage : DataLakeInterface, api_client: AWClientInterface ) -> None:
        self.storage = storage
        self.api = api_client
        self.mode = os.environ["DEV_MODE"]

    def run_politicians_pipeline(self):
        records : list[dict] = []
        offset = 0
        path = f"{self.mode}/raw/abgeordnetenwatch/api/politicians.jsonl"
        if self.storage.exists(path):
            self.storage.delete(path)

        politician_ids = []
        for rec in self.storage.read_jsonl(f"{self.mode}/raw/abgeordnetenwatch/api/mandates.jsonl"):
            politician_ids.append(rec["politician_id"])

        for politician in self.api.get_all_politician(politician_ids):
            extracted_data = self._extract_politician(politician)
            records.append(extracted_data)
            if len(records) > 2000:
                data = self._to_jsonl(records)
                self.storage.append(path, data, offset)
                offset += len(data)
                records.clear()
        # Rest schreiben
        if records:
            data = self._to_jsonl(records)
            self.storage.append(path, data, offset)

    def run_candidacies_mandates_pipeline(self):
        records : list[dict] = []
        for each in self.api.get_all_mandates():
            extracted_data = self._extract_mandates(each)
            records.append(extracted_data)

        self.storage.write(f"{self.mode}/raw/abgeordnetenwatch/api/mandates.jsonl", self._to_jsonl(records))


    def run_votes_pipeline(self):
        records : list[dict] = []
        offset = 0
        path = f"{self.mode}/raw/abgeordnetenwatch/api/votes.jsonl"
        if self.storage.exists(path):
            self.storage.delete(path)

        for rec in self.storage.read_jsonl(f"{self.mode}/raw/abgeordnetenwatch/api/polls.jsonl"):
            if rec["parliament_period_id"] != 161:
                continue
            for vote in self.api.get_all_votes(rec["poll_id"]):
                extracted_data = self._extract_vote(vote)
                records.append(extracted_data)
            if len(records) > 2000:
                data = self._to_jsonl(records)
                self.storage.append(path, data, offset)
                offset += len(data)
                records.clear()
        # Rest schreiben
        if records:
            data = self._to_jsonl(records)
            self.storage.append(path, data, offset)

    def run_polls_pipeline(self):
        records : list[dict] = []
        for each in self.api.get_all_polls():
            extracted_data = self._extract_poll(each)
            records.append(extracted_data)

        self.storage.write(f"{self.mode}/raw/abgeordnetenwatch/api/polls.jsonl", self._to_jsonl(records))

    def run_party_pipeline(self):
        records : list[dict] = []
        for each in self.api.get_all_parties():
            extracted_data = self._extract_party(each)
            records.append(extracted_data)

        self.storage.write(f"{self.mode}/raw/abgeordnetenwatch/api/parties.jsonl", self._to_jsonl(records))

    def run_fraction_pipeline(self):
        records : list[dict] = []
        for each in self.api.get_all_fractions():
            extracted_data = self._extract_fraction(each)
            records.append(extracted_data)

        self.storage.write(f"{self.mode}/raw/abgeordnetenwatch/api/fractions.jsonl", self._to_jsonl(records))
        
    def _extract_poll(self, data):
        record = DefaultDict()
        record["poll_id"] = data.get("id")
        record["label"] = data.get("label")
        record["field_accepted"] = data.get("field_accepted")
        record["field_intro"] = data.get("field_intro")
        record["field_poll_date"] = data.get("field_poll_date")
        record["parliament_period_label"] = data.get("field_legislature", {}).get("label")
        record["parliament_period_id"] = data.get("field_legislature", {}).get("id")
        return record    

    def _extract_vote(self, data):
        record = DefaultDict()
        record["mandate_id"] = data.get("mandate", {}).get("id")
        record["mandate_label"] = data.get("mandate", {}).get("label")
        record["mandate_api_url"] = data.get("mandate", {}).get("api_url")
        record["poll_id"] = data.get("poll", {}).get("id")
        record["poll_label"] = data.get("poll", {}).get("label")
        record["vote"] = data.get("vote")
        record["reason_no_show"] = data.get("reason_no_show")
        record["reason_no_show_other"] = data.get("reason_no_show_other")
        record["fraction_id"] = data.get("fraction", {}).get("id")
        record["fraction_label"] = data.get("fraction", {}).get("label")
        return record

    def _extract_party(self, data):
        record = DefaultDict()
        record["party_id"] = data.get("id")
        record["party_label"] = data.get("label")
        record["full_name"] = data.get("full_name")
        record["short_name"] = data.get("short_name")
        return record
    
    def _extract_fraction(self, data):
        record = DefaultDict()
        record["fraction_id"] = data.get("id")
        record["fraction_label"] = data.get("label")
        record["full_name"] = data.get("full_name")
        record["short_name"] = data.get("short_name")
        record["parliament_period_id"] = data.get("legislature", {}).get("id")
        return record


    def _extract_politician(self, data):
        record = DefaultDict()
        record["politician_id"] = data.get("id")
        record["politician_label"] = data.get("label")
        record["first_name"] = data.get("first_name")
        record["last_name"] = data.get("last_name")
        record["sex"] = data.get("sex")
        record["year_of_birth"] = data.get("year_of_birth")
        record["last_name"] = data.get("last_name")
        record["party_label"] = data.get("party", {}).get("label")
        record["party_id"] = data.get("party", {}).get("id")
        record["education"] = data.get("education")
        record["mdb_stammdata_id"] = data.get("ext_id_bundestagsverwaltung")
        record["qid_wikidata"] = data.get("qid_wikidata")
        record["field_title"] = data.get("field_title")
        return record
 
    def _extract_mandates(self, data):
        record = DefaultDict()
        record["mandate_id"] = data.get("id")
        record["mandate_label"] = data.get("label")
        record["id_external_administration"] = data.get("id_external_administration")
        record["id_external_administration_description"] = data.get("id_external_administration_description")
        record["type"] = data.get("type")
        record["parliament_period_id"] = data.get("parliament_period", {}).get("id")
        record["parliament_period_label"] = data.get("parliament_period", {}).get("label")
        record["politician_id"] = data.get("politician", {}).get("id")
        record["fraction_membership"] = data.get("fraction_membership")
        return record

    def _to_jsonl(self, data): return "".join(
        json.dumps(record, ensure_ascii=False) + "\n"
        for record in data
    ).encode("utf-8")






