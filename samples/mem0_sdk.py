# mem0 opensource sdk quick start
# https://docs.mem0.ai/open-source/python-quickstart

# mem0 opensource config
# https://docs.mem0.ai/open-source/configuration

# 配置 deepseek model
# https://docs.mem0.ai/components/llms/models/deepseek

# 配置 ollama embedding
# https://docs.mem0.ai/components/embedders/models/ollama

# 配置 reranker
# https://docs.mem0.ai/components/rerankers/config

# 配置 vectordb chroma
# https://docs.mem0.ai/components/vectordbs/dbs/chroma


"""
这里需要配置的就是：
llm_model
embedding_model
reranker
vectordb
"""

import argparse
import os

from dotenv import load_dotenv
from mem0 import Memory

load_dotenv()

# os.environ["DEEPSEEK_API_KEY"] = "your-api-key"
# os.environ["OPENAI_API_KEY"] = "your-api-key"  # for embedder model

config = {
    "llm": {
        "provider": "deepseek",
        "config": {
            # "model": "deepseek-flash",  # default model
            "deepseek_base_url": "http://127.0.0.1:9355/zen/go/v1",
            "model": "deepseek-v4.1-flash",
            "api_key": os.environ["OPENCODE_GO_API_KEY"],
            "temperature": 0.2,
            "max_tokens": 2000,
            "top_p": 1.0,
        },
    },
    "embedder": {
        "provider": "ollama",
        "config": {"model": "embeddinggemma-2:440m"},
    },
    "reranker": {
        "provider": "llm_reranker",
        "config": {
            "provider": "deepseek",
            "deepseek_base_url": "http://127.0.0.1:9355/zen/go/v1",
            "model": "deepseek-v4.1-flash",
            "api_key": os.environ["OPENCODE_GO_API_KEY"],
            "temperature": 0.2,
            "max_tokens": 2000,
            "top_p": 1.0,
        },
    },
    # "vector_store": {
    #     "provider": "chroma",
    #     "config": {
    #         "collection_name": "mem0_test",
    #         "path": "db/mem0.db",
    #         # Optional: ChromaDB Cloud configuration
    #         # "api_key": "your-chroma-cloud-api-key",
    #         # "tenant": "your-chroma-cloud-tenant-id",
    #     },
    # },
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "collection_name": "my_memories",  # 集合名称，默认 "mem0"
            "host": "127.0.0.1",
            "port": 6333,
            "embedding_model_dims": 768
        }
    }
    # "vector_store": {
    #     "provider": "qdrant",
    #     "config": {"collection_name": "test", "path": "db/qdrant_mem", "on_disk": True, "embedding_model_dims": 768},
    # },
}


def sample_add():
    m = Memory.from_config(config)

    messages = [
        {"role": "user", "content": "Hi, I'm Alex. I love basketball and gaming."},
        {"role": "assistant", "content": "Hey Alex! I'll remember your interests."},
    ]
    m.add(messages, user_id="alex")


def sample_search():
    m = Memory.from_config(config)

    results = m.search("What do you know about me?", filters={"user_id": "alex"})
    print(results)


def reset_mem():
    m = Memory.from_config(config)
    m.reset()


def main():
    parser = argparse.ArgumentParser(description="Run a Mem0 SDK sample.")
    parser.add_argument(
        "sample",
        choices=("1", "2", "3"),
        help="1: sample1_add, 2: sample1_add2, 3: reset_mem",
    )
    args = parser.parse_args()

    samples = {
        "1": sample_add,
        "2": sample_search,
        "3": reset_mem,
    }
    samples[args.sample]()


if __name__ == "__main__":
    main()
