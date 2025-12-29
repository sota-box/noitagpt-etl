from openai import OpenAI


openai_api_key = "EMPTY" # vLLM does not require an API key by default
openai_api_base = "http://localhost:5000/v1" 

client = OpenAI(
    api_key=openai_api_key,
    base_url=openai_api_base
    )

model_name = "BAAI/bge-m3"

response = client.embeddings.create(
    input=["noita is cool game!","that is great!"],
    model=model_name,
)
result = response.data

assert len(result) > 0, "Vectorizer data probably empty. Make sure to run weaviate_vectorization.py beforehand"

res = [elem.embedding for elem in response.data]

print(len(res))