from openai import OpenAI
import os
from dotenv import load_dotenv
from tqdm import tqdm
import logging
load_dotenv()


openai_api_key = "EMPTY" 
embedder_api_base = os.getenv("EMBEDDER_API_BASE") # url with /v1 at the end, for ex "http://localhost:5000/v1"
embedder_name = os.getenv("EMBEDDER_NAME")

def init_embedder() -> OpenAI:
    """
    Initializates openai compatible client, using base_url and api_key provided in .env file.
    Vllm does not require openai_api_key, so any non emplty string will be accepted.

    Notes for later (security reasons):
    - add api key
    - app ssl/ sercificates for https support

    :return: OpenAI object to work with embedder
    :rtype: OpenAI
    """
    try:
        embedder_client = OpenAI(
            api_key=openai_api_key,
            base_url=embedder_api_base
        )
        return embedder_client
    except Exception as e:
        logging.error("Error occured on OpenAI embedder model init." \
        " Make sure that vllm is running and base_url is set properly")
        raise e
        


def embed_text(client: OpenAI, text: list[str]) -> list[list[float]]:
    """
    Embed all document chunks (array of text string), each text string into single vector. 
    Needed for retrieval because search basicly works by comparing question and data chunk vectors.

    :param client: Description
    :type client: OpenAI
    :param text: text to embed

    :type text: list[str]
    :return: returns 2d array of [embedder fixed length * num_of_docs], that depends on embedder model.
    :rtype: list[list[float]]
    """

    response = client.embeddings.create(
        input=text,
        model=embedder_name,
    )
    res = [elem.embedding for elem in response.data]

    return res
