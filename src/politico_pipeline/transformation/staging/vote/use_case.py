# use_case.py
from datetime import date
from politico_pipeline.storage.datalake_interface import DataLakeInterface
import pandas as pd
import json
from tabulate import tabulate
import shortuuid

def transform_vote(storage: DataLakeInterface, mode: str) -> None:
    # TODO

    raw_path = f"{mode}/raw/abgeordnetenwatch/api/votes.jsonl"
    staged_path = f"{mode}/staging/vote"
    staged_parquet = f"{staged_path}/vote.parquet"
    staged_csv = f"{staged_path}/vote.csv"
    staged_politican = f"{mode}/staging/politician/politician.parquet"
    raw_mandate = f"{mode}/raw/abgeordnetenwatch/api/mandates.jsonl"

    df_politician = storage.read_parquet(staged_politican)
    df_mandate = pd.DataFrame(storage.read_jsonl(raw_mandate))
    df_raw = pd.DataFrame(storage.read_jsonl(raw_path))

    df_mandate = df_mandate[["mandate_id", "politician_id"]]

    df_mandate.rename(columns={"politician_id": "aw_politician_id"}, inplace=True)

    df_limit_enriched = df_raw.merge(df_mandate, how="left", on="mandate_id")

    df_politician = df_politician[df_politician["aw_politician_id"].notna()]

    df_limit_enriched = df_limit_enriched.merge(df_politician, on="aw_politician_id", how="left")

    cols = ["poll_id", "vote", "reason_no_show", "reason_no_show_other", "politician_id"]

    df_selected = df_limit_enriched[cols]

    print("selected:", len(df_selected))

    print(
        "selected unique:",
        df_selected[["poll_id", "politician_id"]]
            .drop_duplicates()
            .shape[0]
    )

    df_staged = storage.read_parquet(staged_parquet)
    
    df_new = (
    pd.concat([df_staged, df_selected])
    .drop_duplicates(subset=["poll_id", "politician_id"], keep="last")
    .sort_values("vote_id"))

    df_new["vote_id"] = range(1, len(df_new) + 1)

    storage.write_parquet(staged_parquet, df_new)
    storage.write_csv(staged_csv, df_new)



from politico_pipeline.storage.azure_storage import AzureDataLakeStorage
import os

if __name__ == "__main__":
    adls = AzureDataLakeStorage()
    transform_vote(adls, os.environ["DEV_MODE"])