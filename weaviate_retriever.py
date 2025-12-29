import os
import weaviate
import json
import requests
from typing import Optional
from dotenv import load_dotenv
from langchain_core.documents import Document
from weaviate.collections.classes.grpc import MetadataQuery
from typing import List 
from openai import OpenAI
from contextlib import contextmanager

def create_weaviate_client() -> weaviate.WeaviateClient:

    return weaviate.connect_to_custom(
        http_host="localhost", # or os.getenv("WEAVIATE_HOST"),
        http_port=int(os.getenv("WEAVIATE_PORT")),
        http_secure=False,
        grpc_host="localhost", # or os.getenv("WEAVIATE_HOST"),
        grpc_port=int(os.getenv("WEAVIATE_GRPC_PORT")),
        grpc_secure=False,
        skip_init_checks=True
    )


def embed_query(input_query: str, openai_client: OpenAI) -> Optional[list]:

    try:
        response = openai_client.embeddings.create(
            input= input_query,
            model= os.getenv("EMBEDDER_NAME")
        )
        return response.data[0].embedding
    
    except Exception as e:
        print(f"Exception {e}")


def get_relevant_documents(weaviate_client: weaviate.WeaviateClient, openai_client: OpenAI,
                            collection_name: str,  query: str, alpha: float = 0.3, k: int = 5) -> List[Document]:
    result = []
    
    query_vector = embed_query(query, openai_client)
    collection = weaviate_client.collections.get(collection_name)
    response = collection.query.hybrid(
        query=query,
        alpha=alpha,
        vector=query_vector,
        limit=k,
        return_metadata=MetadataQuery(score=True),
    )


    for obj in response.objects:
        props = obj.properties
        page_content = props.pop("page_content")
        result.append(Document(page_content=page_content, metadata=props))
    return result


def retrieve(question:str, top_k: int = 5, alpha=0.3):
    """
    Docstring for retrieve
    
    :param question: Description
    :type question: str
    :param top_k: max checks to retrieve (default = 5)
    :type top_k: int
    :param alpha: percentage of keyword search vs semantic search (default = 0.3),
      0 means fully key search, 1 fully semantic (vecotor similarity) search
    """
    load_dotenv()
    
    weaviate_client = create_weaviate_client()
    collection_name = os.getenv("COLLECTION_NAME")
    
    openai_client = OpenAI(api_key='none', base_url=os.getenv("EMBEDDER_API_BASE"))
    
    res = get_relevant_documents(weaviate_client=weaviate_client, 
                                 collection_name=collection_name, 
                                 query=question,
                                 openai_client=openai_client,
                                k=top_k, alpha=alpha)
    weaviate_client.close()
    return res


if __name__ == "__main__":
    print(retrieve("How to kill Steve with the statue?", top_k=5))#, top_k=10
    