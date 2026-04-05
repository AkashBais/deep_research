
from langchain_core.prompts import ChatPromptTemplate 
from langchain_core.messages import merge_message_runs
from typing import Dict

from ..utils.utils import singleton
from functools import lru_cache
from .prompt_aftifacts import default_prompt_artifacts
from .schema_aftifacts import DefaultOutputSchema
from .agent_base import AgentBase
from functools import reduce
from langchain_core.runnables import Runnable

from ..utils.logger import setup_logger
logger = setup_logger()

@singleton
class AgentFactory:
    """
    Initialize factory with LLM configurations
    
    Args:
        llm_factory: Configured language model factory
    """
    
    def __init__(self,llm_factory,agents:Dict[str,AgentBase]):
        
        self.llm_factory = llm_factory
        self.agents= agents
        self.agent_registry = {}
        

    # Methods for agent attribute retrival 
    def _get_agent_system_prompt(self,agent_type:str) -> str:
        system_prompt = {}
        for name, instance in self.agents.items():
            system_prompt[name] = instance.get_system_prompt()

        return system_prompt.get(agent_type, self._get_defaults(default_type = "agent_artifact")) 
    
    def _get_agent_artifacts(self,agent_type: str) -> Dict:
        artifacts = {}
        for name, instance in self.agents.items():
            artifacts[name] = instance.get_artifacts()

        return artifacts.get(agent_type, self._get_defaults(default_type = "agent_artifact"))
    
    def _create_state_handeler(self,agent_type: str):
        """Creates agent-specific state preprocessing chains"""
        handlers = {}
        for name, instance in self.agents.items():
            handlers[name] = instance.get_state_handler()
                
        return handlers.get(agent_type, lambda state: state)
    
    def _create_output_schema(self,agent_type: str):
        """Creates agent-specific output schemas"""
        schema = {}
        for name, instance in self.agents.items():
            schema[name] = instance.get_output_schema()

        return schema.get(agent_type, self._get_defaults(default_type = "output_schema"))
    
    def _create_agent_inputs(self,agent_type: str):
        """Returns agent-specific input template"""
        templates = {}
        for name, instance in self.agents.items():
            templates[name] = instance.get_input_schema()
            
        
        return templates[agent_type]
    
    def _get_agent_custome_code(self,agent_type):
        code = {}
        for name, instance in self.agents.items():
            code[name] = instance._custome_agent_process() if hasattr(instance, "_custome_agent_process") and callable(getattr(instance, "_custome_agent_process")) else (None,None)
            
        return code.get(agent_type,(None,None)) 
     
    def _get_llm(self,agent_type):
        """Creates agent-specific llms"""
        llms = {}
        for name, instance in self.agents.items():
            llms[name] = instance.get_llm()
             
        return llms.get(agent_type, "default")  
           
           
    # Cached version of methods for agent attribute retrival        
    @lru_cache(maxsize=7)
    def _get_cached_system_prompt(self, agent_type: str) -> Dict:
        """Cached artifact retrieval with LRU strategy"""
        return self._get_agent_system_prompt(agent_type)
       
    @lru_cache(maxsize=7)
    def _build_system_prompt(self,agent_type:str) -> str:
        logger.info(f" {agent_type} system prompt created")
        return self._get_cached_system_prompt(agent_type = agent_type).format(**self._get_cached_artifacts(agent_type = agent_type),agent_type = agent_type)
        
    @lru_cache(maxsize=7)
    def _get_cached_artifacts(self, agent_type: str) -> Dict:
        """Cached artifact retrieval with LRU strategy"""
        return self._get_agent_artifacts(agent_type)
    

    
    @lru_cache(maxsize=7)
    def _get_cached_state_handeler(self, agent_type: str) -> Dict:
        """Cached artifact retrieval with LRU strategy"""
        logger.info(f" {agent_type} state handeler {self._create_state_handeler(agent_type)}")
        return self._create_state_handeler(agent_type)
    

    
    @lru_cache(maxsize=7)
    def _get_cached_output_schema(self, agent_type: str) -> Dict:
        """Cached artifact retrieval with LRU strategy"""
        logger.info(f" {agent_type} output schema {self._create_output_schema(agent_type)}")
        return self._create_output_schema(agent_type)
    

    
    
    @lru_cache(maxsize=7)
    def _get_cached_agent_inputs(self, agent_type: str) -> Dict:
        """Cached artifact retrieval with LRU strategy"""
        logger.info(f" {agent_type} input schema {self._create_agent_inputs(agent_type)}")
        return self._create_agent_inputs(agent_type)
    

    @lru_cache(maxsize=7)
    def _cached_agent_custome_code(self,agent_type):
        """Returns agent-specific custome code to run in chain"""
        logger.info(f" {agent_type} custome code {self._get_agent_custome_code(agent_type)}")
        return self._get_agent_custome_code(agent_type)
    
    @lru_cache(maxsize=7)  
    def _get_cached_llm(self,agent_type):
        """Cached llm retrieval with LRU strategy"""
        logger.info(f" {agent_type} llm type {self._get_llm(agent_type)}")
        return self._get_llm(agent_type)
         
    
     
    
    def _validate_agent_type(self, agent_type: str):
        """Ensures agent type is supported"""
        if agent_type not in self.agents.keys():
            raise ValueError(f"Invalid agent type: {agent_type}. Valid types: {self.agents.keys()}")
     
           
    def _build_agent_prompt(self, agent_type: str):
        
        ai_input = self._get_cached_agent_inputs(agent_type)
        
        if ai_input is None:
            return ChatPromptTemplate(
            [
                ("system",self._build_system_prompt(agent_type))
            ]
            )
            
        return ChatPromptTemplate(
            [
                ("system",self._build_system_prompt(agent_type)),
                ("ai",ai_input)
            ]
        )
    

        
    def _build_processing_chain(self, agent_type: str, prompt: ChatPromptTemplate, llm) -> Runnable:
        
        """Builds processing chain with dynamic custom code insertion"""
        custom_code, chain_index = self._cached_agent_custome_code(agent_type)
        
        # Initialize chain components
        chain_parts = [self._get_cached_state_handeler(agent_type)]
        
        # Define default chain steps
        default_steps = [
            prompt,
            merge_message_runs(),
            llm.with_structured_output(
                schema=self._get_cached_output_schema(agent_type),
                method="function_calling",
                strict=False
            )
        ]

        # Insert custom code at specified index
        if custom_code and chain_index is not None:
            for idx in range(len(default_steps) + 1):  # +1 for post-LLM insertion
                if idx == chain_index:
                    chain_parts.append(custom_code)
                if idx < len(default_steps):
                    chain_parts.append(default_steps[idx])
        else:
            chain_parts.extend(default_steps)
        
        logger.info(f" {agent_type} chain initiated")
        
        # Build final chain using functional composition
        return reduce(lambda a,b: a | b, chain_parts)
      

     
       
    def create_agent(self,agent_type: str):
        logger.info(f"Initializing agent {agent_type}")
        llm = self.llm_factory.get(self._get_llm(agent_type),self.llm_factory["default"])
        if agent_type not in self.agent_registry:
            prompt = self._build_agent_prompt(agent_type = agent_type)
            chain = self._build_processing_chain(agent_type = agent_type,prompt = prompt,llm = llm)
            self.agent_registry[agent_type] = chain
        
        logger.info(f"Initializing agent {agent_type} completed")
        return self.agent_registry[agent_type]
    
    @lru_cache(maxsize=2)
    def _get_defaults(self,default_type: str):
        if default_type == "output_schema":
            return DefaultOutputSchema
        
        if default_type == "agent_artifact":
            return default_prompt_artifacts