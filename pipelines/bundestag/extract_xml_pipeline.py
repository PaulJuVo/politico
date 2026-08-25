from core.repositories.datalake_interface import DataLakeInterface
from pprint import pprint
from typing import DefaultDict
import os
import json
from lxml import etree

class ExtractXMLPipeline():
    def __init__(self, storage : DataLakeInterface) -> None:
        self.storage = storage
        self.mode = os.environ["DEV_MODE"]


    def run_mdb_stammdata(self):
        xml = self.storage.read(f"{self.mode}/raw/bundestag/download/MDB_STAMMDATEN.XML")
        data = self.extract_xml_data(xml)
        self.storage.write(f"{self.mode}/raw/bundestag/download/MDB_STAMMDATEN.JSON", self.to_json(data))


    def extract_xml_data(self, xml_data):
        
        parser = etree.XMLParser(ns_clean=True, encoding="utf-8")
        tree = etree.fromstring(xml_data, parser)
        records = []

        for mdb in tree.xpath("//MDB"):
            record = {
                "mdb_stammdata_id": mdb.findtext("ID"),
                "nachname": mdb.findtext("NAMEN/NAME/NACHNAME"),
                "vorname": mdb.findtext("NAMEN/NAME/VORNAME"),
                "anrede_titel": mdb.findtext("NAMEN/NAME/ANREDE_TITEL"),
                "historie_von": mdb.findtext("NAMEN/NAME/HISTORIE_VON"),
                "historie_bis": mdb.findtext("NAMEN/NAME/HISTORIE_BIS"),
                "geburtsdatum": mdb.findtext("BIOGRAFISCHE_ANGABEN/GEBURTSDATUM"),
                "geburtsort": mdb.findtext("BIOGRAFISCHE_ANGABEN/GEBURTSORT"),
                "geburtsland": mdb.findtext("BIOGRAFISCHE_ANGABEN/GEBURTSLAND"),
                "sterbedatum": mdb.findtext("BIOGRAFISCHE_ANGABEN/STERBEDATUM"),
                "geschlecht": mdb.findtext("BIOGRAFISCHE_ANGABEN/GESCHLECHT"),
                "beruf": mdb.findtext("BIOGRAFISCHE_ANGABEN/BERUF"),
                "partei_kurz": mdb.findtext("BIOGRAFISCHE_ANGABEN/PARTEI_KURZ"),
                "vita_kurz": mdb.findtext("BIOGRAFISCHE_ANGABEN/VITA_KURZ"),
            }
            records.append(record)
        return records
        
    
    def to_json(self, data): return json.dumps(data, indent=4).encode("utf-8")




