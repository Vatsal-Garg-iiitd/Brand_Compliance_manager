import os 
import glob
from dotenv import load_dotenv
import logging
load_dotenv(override=True)

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_openai import AzureOpenAIEmbeddings
from langchain_community.vectorstores import AzureSearch

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


logger=logging.getLogger("indexer")

def index_docs():
    curr_dir= os.path.dirname(os.path.abspath(__file__))
    file_dir=os.path.join(curr_dir,"../../backend/data")
    logger.info("=" * 60)
    logger.info("Environment Configuration Check:")
    logger.info(f"AZURE_OPENAI_ENDPOINT: {os.getenv('AZURE_OPENAI_ENDPOINT')}")
    logger.info(f"AZURE_OPENAI_API_VERSION: {os.getenv('AZURE_OPENAI_API_VERSION')}")
    logger.info(f"Embedding Deployment: {os.getenv('AZURE_OPENAI_EMBEDDING_DEPLOYMENT', 
                                                   'text-embedding-3-small')}")
    logger.info(f"AZURE_SEARCH_ENDPOINT: {os.getenv('AZURE_SEARCH_ENDPOINT')}")
    logger.info(f"AZURE_SEARCH_INDEX_NAME: {os.getenv('AZURE_SEARCH_INDEX_NAME')}")
    logger.info("=" * 60)


    required_vars = [
        "AZURE_OPENAI_ENDPOINT",
        "AZURE_OPENAI_API_KEY",
        "AZURE_SEARCH_ENDPOINT",
        "AZURE_SEARCH_API_KEY",
        "AZURE_SEARCH_INDEX_NAME"
    ]
    missing_vars=[var for var in required_vars if not os.getenv(var)]
    if missing_vars:
        logger.log(f"Missing required environment variables: {missing_vars}")
        logger.log("Check your env file and add the missing variables values/keys")
        return
    try: 
        logger.info("Initializing OPEN AI embedding model")
        embeddings=AzureOpenAIEmbeddings(
            azure_deployment=os.getenv('AZURE_OPENAI_EMBEDDING_DEPLOYMENT','text-embedding-3-small'),
            azure_endpoint=os.getenv('AZURE_OPENAI_ENDPOINT'),
            api_key=os.getenv("AZURE_SEARCH_API_KEY"),
            openai_api_version=os.getenv('AZURE_OPENAI_API_VERSION') 
        )
        logger.log("Succesfully initialized the embedding model")
    except Exception as e:
        logger.error(f"Failed to initialize model: {e}")
        logger.error("Please verify your Azure embedding model endpoint and api key")
        return
    

    try: 
        logger.info("Initializing Azure AI search vector store")
        vector_store=AzureSearch(
            azure_search_endpoint=os.getenv('AZURE_SEARCH_ENDPOINT'),
            azure_search_key=os.getenv('AZURE_SEARCH_API_KEY'),
            index_name=os.getenv("AZURE_SEARCH_INDEX_NAME"),
            embedding_function=embeddings.embed_query
        )
        logger.log("Succesfully initialized the Azure Search")
    except Exception as e:
        logger.error(f"Failed to initialize Azure Search vector store: {e}")
        logger.error("Please verify your Azure search vector store endpoint and api key")
        return
    
    pdf_files=glob.glob(os.path.join(file_dir,"*.pdf"))
    if not pdf_files:
        logger.warning(f"No PDFs found in the {file_dir}")
    logger.info(f"found {len(pdf_files)} files")
    
    all_splits=[]

    for file_paths in pdf_files:
        try:
            logger.info(f"Loading{ os.path.basename(file_paths)}")
            loader=PyPDFLoader(file_path=file_paths)
            raw_docs=loader.load()

            splitter=RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200
            )
            splits=splitter.split_documents(raw_docs)
            for split in splits:
                split.metadata("source")=os.path.basename(file_paths)
            all_splits.extend(splits)
            logger.info(f"Split into {len(splits)} chunks")
        except Exception as e:
            logger.error("Couldn't able to load the file and split the data")
        if all_splits:
            logger.info("Adding the data to Azure vector store")


    if all_splits:
        logger.info(f"Uploading all the {len(all_splits)} chunks to the vector store ")
        try:
            vector_store.add_documents(documents=all_splits)
            logger.info("Successfully upploaded to the vector store")
        except Exception as e:
            logger.error("Unable to upload the documents to the vector store")
            return
    else:
        logger.warning("No document to process")

if __name__=="__main__":
    index_docs()

            


    