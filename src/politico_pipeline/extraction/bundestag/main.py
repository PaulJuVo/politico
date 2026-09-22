from src.politico_pipeline.storage.azure_storage import AzureDataLakeStorage
from src.politico_pipeline.api_clients.dip.api_client import DipClient
from src.politico_pipeline.extraction.bundestag import extract_pipeline as pipeline, extract_xml_pipeline


if __name__ == "__main__":

    adls = AzureDataLakeStorage()
    dip_client = DipClient()

    extract_pipeline = pipeline.ExtractPipeline(adls, dip_client)
    xml_pipeline = extract_xml_pipeline.ExtractXMLPipeline(adls)

    #extract_pipeline.run_person_pipeline()
    #extract_pipeline.run_plenarprotocol_pipeline()
    xml_pipeline.run_mdb_stammdata()


    
    