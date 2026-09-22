# use_case.py
from datetime import date
from politico_pipeline.storage.datalake_interface import DataLakeInterface
import pandas as pd
import json
from tabulate import tabulate
import shortuuid

def transform_poll(storage: DataLakeInterface, mode: str) -> None:
    # TODO

    raw_poll_path = f"{mode}/raw/abgeordnetenwatch/api/polls.jsonl"
    staged_poll_path = f"{mode}/staging/poll"
    staged_parquet = f"{staged_poll_path}/poll.parquet"
    staged_csv = f"{staged_poll_path}/poll.csv"

    df_raw = pd.DataFrame(storage.read_jsonl(raw_poll_path))

    df_staged = storage.read_parquet(staged_parquet)

    df_new = (
    pd.concat([df_staged, df_raw])
    .drop_duplicates(subset=["poll_id"], keep="last")
    .sort_values(["field_poll_date", "poll_id"]))

    df_new = df_new.astype({"poll_id" : "Int64", "parliament_period_id": "Int64"})

    storage.write_parquet(staged_parquet, df_new)
    storage.write_csv(staged_csv, df_new)



from politico_pipeline.storage.azure_storage import AzureDataLakeStorage
import os

if __name__ == "__main__":
    adls = AzureDataLakeStorage()
    transform_poll(adls, os.environ["DEV_MODE"])