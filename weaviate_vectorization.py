import re
import time
import os
import dotenv
import copy
from tqdm import tqdm
from typing import List
import pandas as pd
from langchain_core.documents.base import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from weaviate.classes.config import Configure, VectorDistances, Property, DataType
import weaviate 
from pathlib import Path
from utils.embedder_client import init_embedder, embed_text
import logging
from dotenv import load_dotenv
load_dotenv()

logging.basicConfig(format='%(levelname)s:%(message)s', level=logging.INFO)

SOURCE_PATH = './input_data_v2'
embedder_client = init_embedder()

def get_splitter(chunk_size: int, chunk_overlap: int) -> RecursiveCharacterTextSplitter:
    """
    Splits data into chunks of almose equal size.
    Can be tuned later with idea that chunk_size ~ size of each entry for answer
    
    Notes
    - Try MarkdownSplitter later

    :param chunk_size: Description
    :type chunk_size: int
    :param chunk_overlap: Description
    :type chunk_overlap: int
    :return: Description
    :rtype: RecursiveCharacterTextSplitter
    """
    return RecursiveCharacterTextSplitter(chunk_size=chunk_size,
                                          chunk_overlap=chunk_overlap, separators=['\n\n', r'}}', r'}}\n', " "])
    # separators=["\n\n", "\n", " ", ""] as default. separators mean that data can be split ONLY if ends with separator 
    # but also does not exceed chunk_size


def chunks_preprocessing(chunks: List[Document]) -> List[Document]:
    assert "title" in chunks[0].metadata, "Metadata should contain a title"
    title = chunks[0].metadata["title"]
 
 
    new_chunks = []
    for chunk in chunks:
        if title in chunk.page_content.split("\n")[0]:
            continue
        page_content = title + "\n" + chunk.page_content
        metadata = copy.deepcopy(chunk.metadata)
        new_chunk = Document(page_content=page_content, metadata=metadata)
        new_chunks.append(new_chunk)
    return new_chunks
 
#def extract_links(page_content: str) ->str:

 #   return #re.findall(pattern="{{https:.*}}", string=page_content)


def main():
    try:
        vectorstore_client = weaviate.connect_to_local() # connect_to_custom for any cusotm url + ports 
    except Exception as e:
        logging.error(f"Error connecting Weaviate {e}. Make sure weaviate istance is runnig in docker. \
                       Also check that host, port and grpc_port set propery if using connect_to_custom() ")


    # example links to injest in all chunks:
    # -{{https://www.youtube.com/watch?v=bfL4_msbCC4|description=Easy Ways To Kill Stevari - DunkOrSlam}}
    # -{{https://www.youtube.com/watch?v=G2H96KTKzO4|description=Don't Be Afraid To Anger The Gods - FuryForged}}
    # -

    vectorstore_client.collections.delete(os.getenv("COLLECTION_NAME"))
    collection = vectorstore_client.collections.create(
        name=os.getenv("COLLECTION_NAME"),
        vectorizer_config=Configure.Vectorizer.none(),
        vector_index_config=Configure.VectorIndex.hnsw(distance_metric=VectorDistances.COSINE),
        properties=[
            Property(name="page_content", data_type=DataType.TEXT),
            Property(name="page_link", data_type=DataType.TEXT, skip_vectorization=True),
            Property(name="video_links", data_type=DataType.TEXT_ARRAY, skip_vectorization=True),
        ]
    )
 
    text_splitter = get_splitter(int(os.getenv("CHUNK_SIZE")), int(os.getenv("CHUNK_OVERLAP")))
 
    files = os.listdir(SOURCE_PATH)
    file_paths = list(map(lambda x: os.path.join(SOURCE_PATH, x), files))
    docs = []
 
    for path in tqdm(file_paths):
        with open(path, "r", encoding='utf-8') as file:
            doc_content = file.read()

        # this block to add links_data to all chunks:
        links_data = re.findall(pattern="{{https:.*}}", string=doc_content)

        # process_links:
        for link in links_data:
            link = link.replace("_ ", ":_")
            link = link.replace(" ", "%20")

        doc_content = re.sub(pattern="{{https:.*}}", string=doc_content, repl='')
        filename = Path(path).stem
        
        # filename to include in link later:
        filename  = filename.replace("_ ", ":_")
        filename  = filename.replace(" ", "%20")
        doc = Document(
            page_content=doc_content,
            metadata={"page_link": f"https://noita.wiki.gg/{filename}",
                      "video_links": links_data}
        )




        chunks = text_splitter.split_documents([doc])


        docs.extend(chunks)
 
    page_content = list(map(lambda x: x.page_content, docs))
    metadata = list(map(lambda x: x.metadata, docs))

    start_time = time.time()
    vectors = embed_text(client=embedder_client, text=page_content)
    end_time = time.time()
    logging.info(f'vectorization of {len(docs)} data chunks completed succesfully in {end_time - start_time} seconds')

 
    with collection.batch.dynamic() as batch:
        for i in tqdm(range(len(vectors))):
            props = {"page_content": page_content[i]}
            props.update(metadata[i])
            batch.add_object(properties=props, vector=vectors[i])


    vectorstore_client.close()
 
if __name__ == "__main__":
    dotenv.load_dotenv()
    main()
 