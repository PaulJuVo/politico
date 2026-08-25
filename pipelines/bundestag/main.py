from infrastructure.azure.azure_storage import AzureDataLakeStorage
from pipelines.bundestag.api_client import DipClient
from pipelines.bundestag.extract_pipeline import ExtractPipeline
from pipelines.bundestag.extract_xml_pipeline import ExtractXMLPipeline


if __name__ == "__main__":

    adls = AzureDataLakeStorage()
    dip_client = DipClient()

    extract_pipeline = ExtractPipeline(adls, dip_client)
    xml_pipeline = ExtractXMLPipeline(adls)

    extract_pipeline.run_person_pipeline()
    extract_pipeline.run_plenarprotocol_pipeline()
    xml_pipeline.run_mdb_stammdata()


    
    