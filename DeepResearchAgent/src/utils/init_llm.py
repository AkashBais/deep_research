from langchain_groq import ChatGroq
import os
from DeepResearchAgent.src.core.agent_base import AgentBase
from langchain_openai import AzureChatOpenAI
from langchain_openrouter import ChatOpenRouter
# Set your API key as an environment variable (recommended)

class InitLlm():
    
    def __init__(self,model:str):
        self.model = model
    def get_llm(self,
                temperature: int = 0,
                max_tokens:int = 1024,
                timeout:float= None,
                max_retries:int = 2):
        
    #     return AzureChatOpenAI(
    #     azure_endpoint=os.environ["OPENAI_API_BASE"],
    #     temperature=temperature,
    #     openai_api_version="2023-05-15", #"2023-05-15",
    #     deployment_name="Data_Science_01_NBA",
    #     openai_api_key=os.environ["OPENAI_API_KEY"],
    #     openai_api_type="azure",
    #     request_timeout=timeout, # was 15 before 27/09
    #     max_retries=max_retries,
    #     max_tokens = max_tokens, #6144,#4096,
    # )
        
        # Initialize the ChatGroq client
        return ChatGroq(
            model=self.model,  # You can choose other models like "mixtral-8x7b-32768"[3]
            temperature=temperature,  # Controls randomness (0 to 1)[3]
            max_tokens=max_tokens,  # Maximum tokens to generate, None means no limit[3]
            timeout=timeout,  # Request timeout[3]
            max_retries=max_retries,  # Number of retries on failure[3]
            # Alternatively, you can provide API key directly
            api_key= os.environ["GROQ_API_KEY"],
        )

#         return ChatOpenRouter(
#     model=self.model,
#     temperature=temperature,
#     max_tokens=max_tokens,
#     max_retries=max_retries,
#     api_key=os.environ["OPENROUTER_API_KEY"],
# )



