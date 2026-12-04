import json
import os

from dotenv import load_dotenv
from mem0 import MemoryClient

load_dotenv()

MEM0_BASE_URL=os.environ.get("MEM0_BASE_URL", None)
MEM0_API_KEY=os.environ["MEM0_API_KEY"]


client = MemoryClient(api_key=MEM0_API_KEY)

messages = [
  { "role": "user", "content": "Hi, I'm Alex. I'm a vegetarian and I'm allergic to nuts." },
  { "role": "assistant", "content": "Hello Alex! I see that you're a vegetarian with a nut allergy." }
]

client.add(messages, user_id="alex")

query = "What can I cook for dinner tonight?"

result = client.search(query, filters={"user_id": "alex"})

print(json.dumps(result, indent=2))
