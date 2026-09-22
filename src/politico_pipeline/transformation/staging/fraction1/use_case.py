# use_case.py
from datetime import date
from politico_pipeline.storage.datalake_interface import DataLakeInterface
import pandas as pd
import json
from tabulate import tabulate
import shortuuid

def transform_fraction(storage: DataLakeInterface, mode: str) -> None:
    # TODO

    raw_path = f"{mode}/raw/abgeordnetenwatch/api/fractions.jsonl"
    staged_path = f"{mode}/staging/fraction"
    staged_parquet = f"{staged_path}/fraction.parquet"
    staged_csv = f"{staged_path}/fraction.csv"

    df_raw = pd.DataFrame(storage.read_jsonl(raw_path))

    storage.write_parquet(staged_parquet, df_raw)
    storage.write_csv(staged_csv, df_raw)



from politico_pipeline.storage.azure_storage import AzureDataLakeStorage
import os

if __name__ == "__main__":
    adls = AzureDataLakeStorage()
    transform_fraction(adls, os.environ["DEV_MODE"])