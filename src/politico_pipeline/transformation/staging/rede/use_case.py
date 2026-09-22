# use_case.py
from datetime import date
from politico_pipeline.storage.datalake_interface import DataLakeInterface
import pandas as pd
import json
from tabulate import tabulate
import shortuuid

def transform_rede(storage: DataLakeInterface, mode: str) -> None:
    # TODO

    protocol_raw_path = f"{mode}/raw/bundestag/api/plenarprotocol.json"
    rede_processed_path = f"{mode}/staging/rede"
    staged_politican = f"{mode}/staging/politician/politician.parquet"

    df_politician = storage.read_parquet(staged_politican)

    df_rede = storage.read_parquet(rede_processed_path + "/rede.parquet")

    df_pro = pd.DataFrame(json.loads(storage.read(protocol_raw_path)))

    df_exploded = df_pro.explode('redner_ids').drop(columns=["dip_doc_id", "dokumentnummer"])
    df_enriched = df_exploded.merge(df_politician[["mdb_stammdata_id", "politician_id"]], \
                                    "inner",
                                    right_on="mdb_stammdata_id",
                                    left_on="redner_ids")
    df2 = df_enriched

    existing = pd.MultiIndex.from_frame(
    df_rede[["date", "politician_id"]]) 
    
    #existing = pd.DataFrame()
    #df_rede = pd.DataFrame()
    
    current = pd.MultiIndex.from_frame(
        df2[["date", "politician_id"]]
    )
    
    df2_new = df2[~current.isin(existing)].copy()
    # no need for stable rede_id
    #df2_new["rede_id"] = [
    #shortuuid.uuid() for _ in range(len(df2_new))
    #]

    df_new = pd.concat(
        [df_rede, df2_new],
        ignore_index=True)
    
    df_new = df_new.drop(columns=["redner_ids", "mdb_stammdata_id"])
    df_sorted = df_new.sort_values(by=["date", "politician_id"]).copy()
    df_sorted["rede_id"] = [ n + 1 for n in range(len(df_sorted))]

    

    storage.write_parquet(rede_processed_path + "/rede.parquet", df_sorted)
    storage.write_csv(rede_processed_path + "/rede.csv", df_sorted)

from politico_pipeline.storage.azure_storage import AzureDataLakeStorage
import os

if __name__ == "__main__":
    adls = AzureDataLakeStorage()
    transform_rede(adls, os.environ["DEV_MODE"])