## Noita etl
#### What is it?
- This is part of noita regarding data extraction, transformation and voading into vector database for search with LLM later
#### Quick start:
- 1. To run locally, `docker compose up -d` is sinlge comand needed to run vector database, and model that does vectorization
- 2. Then run `python weaviate_vectorization.py` to start vectorization process, `python simple_eval.py` for scoring process (dataset and scoring still in development)
- 3. Everything is ready for using llm! Go to other api [repository](https://github.com/sota-box/noitagpt-api) , run complse + app file there for start.

#### For running not locally:
- Make sure to specify all .env variables properly. For example, ${EMBEDDER_HOST} in compose refers to EMBEDDER_HOST in .env
- You tweak gpu-memory-utilization as dependig on total gpu size. bge-m3 needs 1-1.5 Gb of VRAM. 

#### Notes
- Use host 0.0.0.0 if running locally, tweak env variables in .env file based on `.env.example` file
- All settings were calculated for 8 gb gpu rtx 4060 mobile
- vllm start may take some time. Check EMBEDDER_HOST:PORT url to check. If connection resets that means model is still loading.
- Succesfull loading message be like `(APIServer pid=1) INFO 12-19 09:15:36 [api_server.py:1847] Starting vLLM API server 0 on http://localhost:5000⁠`
- Data for input_data_v2 [here](https://drive.google.com/file/d/1fVo6NWFUlMj9Y3P_iNn9rhTBakjV_REO/view?usp=drive_link)
- Ask https://github.com/WUOTE for parsing code from wiki + raw files.