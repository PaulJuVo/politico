# use_case.py
from datetime import date
from politico_pipeline.storage.datalake_interface import DataLakeInterface
import pandas as pd
import json
from tabulate import tabulate
import shortuuid

def transform_politicians(storage: DataLakeInterface, mode: str) -> None:
    # TODO

    aw_raw_path = f"{mode}/raw/abgeordnetenwatch/api/politicians.jsonl"
    #dip_raw_path = f"{mode}/raw/bundestag/api/person.json"
    dip_raw_mdb_path = f"{mode}/staging/bundestag/download/MDB_STAMMDATEN.JSON"
    staged_politican = f"{mode}/staging/politician/politician.parquet"
    staged_politican_csv = f"{mode}/staging/politician/politician.csv"

    df_politician = storage.read_parquet(staged_politican)

    df_aw =pd.DataFrame(list(storage.read_jsonl(aw_raw_path)))
    df_dip_mdb = pd.DataFrame(json.loads(storage.read(dip_raw_mdb_path)))
    df_dip_mdb_selected = df_dip_mdb[['mdb_stammdata_id', 'nachname', 'vorname', 'anrede_titel', 'geburtsdatum', 'geburtsort',
       'geburtsland', 'sterbedatum', 'geschlecht', 'beruf', 'vita_kurz']]
    df_aw_selected = df_aw[['politician_id', 'politician_label', 'party_id', 'mdb_stammdata_id', 'qid_wikidata']].add_prefix("aw_")
    df_aw_selected = df_aw_selected.astype({"aw_politician_id" : "Int64", "aw_party_id": "Int64"})

    df_union = df_dip_mdb_selected.merge(right= df_aw_selected,left_on="mdb_stammdata_id", right_on="aw_mdb_stammdata_id", how='outer').drop(columns=["aw_mdb_stammdata_id"])
    df_union['politician_id'] = [shortuuid.uuid() for _ in range(len(df_union))]
    df2 = df_union

    df2_new = df2[~df2["mdb_stammdata_id"].isin(df_politician["mdb_stammdata_id"])].copy()
    df2_new["politician_id"] = [shortuuid.uuid() for _ in range(len(df2_new))]
    df_new = pd.concat([df_politician, df2_new], ignore_index=True)

    storage.write_parquet(staged_politican, df_new)
    storage.write_csv(staged_politican_csv,df_new)

from politico_pipeline.storage.azure_storage import AzureDataLakeStorage
import os

if __name__ == "__main__":
    adls = AzureDataLakeStorage()
    transform_politicians(adls, os.environ["DEV_MODE"])