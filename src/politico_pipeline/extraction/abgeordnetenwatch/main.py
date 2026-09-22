from src.politico_pipeline.storage.azure_storage import AzureDataLakeStorage
from src.politico_pipeline.api_clients.aw.api_client import AWCLient
from src.politico_pipeline.extraction.abgeordnetenwatch.extract_pipeline import ExtractPipeline


if __name__ == "__main__":

    adls = AzureDataLakeStorage()
    aw_client = AWCLient()

    extract_pipeline = ExtractPipeline(adls, aw_client)

    #extract_pipeline.run_polls_pipeline()
    extract_pipeline.run_votes_pipeline()
    #extract_pipeline.run_candidacies_mandates_pipeline()
    #extract_pipeline.run_politicians_pipeline()
    #extract_pipeline.run_party_pipeline()
    #extract_pipeline.run_fraction_pipeline()



    
    