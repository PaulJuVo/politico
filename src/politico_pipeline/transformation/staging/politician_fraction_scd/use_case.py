# use_case.py
from datetime import date
from typing import DefaultDict
from politico_pipeline.storage.datalake_interface import DataLakeInterface
import pandas as pd
import json
from tabulate import tabulate
import shortuuid
from pprint import pprint

def create_scd_politican_fraction(storage: DataLakeInterface, mode: str) -> None:
    # TODO

    raw_path_mandate = f"{mode}/raw/abgeordnetenwatch/api/mandates.jsonl"
    path_politician = f"{mode}/staging/politician/politician.parquet"
    staged_path = f"{mode}/staging/politician_fraction_scd"
    staged_parquet = f"{staged_path}/politician_fraction_scd.parquet"
    staged_csv = f"{staged_path}/politician_fraction_scd.csv"

    df_politician = storage.read_parquet(path_politician)
    politicians = []
    mandate = DefaultDict()
    for rec in storage.read_jsonl(raw_path_mandate):
        p_id = rec.get('politician_id')
        if p_id:
            memb_list = rec.get('fraction_membership')
            if isinstance(memb_list, list):
                for membership in memb_list:
                    fraction = membership.get("fraction") or {}

                    mandate = {
                        "valid_from": membership.get("valid_from"),
                        "valid_until": membership.get("valid_until"),
                        "fraction_id": fraction.get("id"),
                        "aw_politician_id": p_id,
                    }
                    politicians.append(mandate)

    df_scd = pd.DataFrame(politicians)

    df_politician = df_politician[df_politician["aw_politician_id"].notna()]
    df_scd_enriched = df_scd.merge(df_politician, on="aw_politician_id", how="left")

    cols = ["politician_id", "fraction_id", "valid_from", "valid_until"]

    df_selected = df_scd_enriched[cols]

    storage.write_parquet(staged_parquet, df_selected)
    storage.write_csv(staged_csv, df_selected)



from politico_pipeline.storage.azure_storage import AzureDataLakeStorage
import os

if __name__ == "__main__":
    adls = AzureDataLakeStorage()
    create_scd_politican_fraction(adls, os.environ["DEV_MODE"])