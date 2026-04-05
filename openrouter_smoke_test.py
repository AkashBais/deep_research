import os
from langchain_openrouter import ChatOpenRouter
from dotenv import load_dotenv

load_dotenv()

llm = ChatOpenRouter(
    model="nvidia/nemotron-3-super-120b-a12b:free",  # or any other known-good free model
    api_key=os.environ["OPENROUTER_API_KEY"],
    temperature=0,
    max_tokens=256,
)

resp = llm.invoke("Say hello in one short sentence.")
print(resp)