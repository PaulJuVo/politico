from infrastructure.azure.azure_storage import AzureDataLakeStorage
from pipelines.abgeordnetenwatch.api_client import AWCLient
from pipelines.abgeordnetenwatch.extract_pipeline import ExtractPipeline


if __name__ == "__main__":

    adls = AzureDataLakeStorage()
    aw_client = AWCLient()

    extract_pipeline = ExtractPipeline(adls, aw_client)

    #extract_pipeline.run_polls_pipeline()
    #extract_pipeline.run_votes_pipeline()
    #extract_pipeline.run_candidacies_mandates_pipeline()
    extract_pipeline.run_politicians_pipeline()



    
    