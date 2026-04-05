from abc import ABC, abstractmethod
# from ..graph.state import AgenticAIState
from typing import Dict, TypedDict
from .prompt_aftifacts import default_prompt_artifacts
from langchain_core.runnables import RunnablePassthrough

class AgentBase(ABC):
    """Abstract base class for agents"""
    def __init__(self):
        pass
    
    @classmethod
    @abstractmethod
    def get_system_prompt(cls):
        raise NotImplementedError("Subclasses must implement agent system prompts")
     
    @classmethod
    @abstractmethod
    def configure(cls):
        raise NotImplementedError("Subclasses must implement configure to confihure the agent parameters. If no configaration is needed return pass in subclass") 
        
    @classmethod
    @abstractmethod
    def get_artifacts(cls):      
        raise NotImplementedError("Subclasses must implement agent artifacts") 
    
    @classmethod
    @abstractmethod
    def get_state_handler(cls):
        """Get preconfigured state processor with validation"""
        def validated_handler(state: Dict) -> Dict:
            if not cls._validate_state(state):
                raise ValueError("Invalid state structure for agent")
            return cls._process_state(state)
        return validated_handler
    
    @classmethod
    @abstractmethod
    def _validate_state(cls, state: Dict) -> bool:
        """Basic state validation (override in subclasses)"""
        return isinstance(state,TypedDict)
    
    @classmethod
    @abstractmethod
    def _process_state(cls, state: Dict) -> Dict:
        """Default state processing (override in subclasses)"""
        return {**state, 'agent_type': cls.__name__}
    
    
     
    @classmethod
    @abstractmethod
    def get_output_schema(cls):
        """Define agent-specific output schema"""
        raise NotImplementedError("Subclasses must implement output schema") 
    
    @classmethod
    @abstractmethod
    def get_llm(cls):
        """Return LLM configuration key"""
        raise NotImplementedError("Subclasses must specify LLM configuration")
    
    @classmethod
    @abstractmethod
    def get_input_schema(cls):
        """Return input schema format"""
        raise NotImplementedError("Subclasses must specify LLM input schema")
    
    @classmethod
    @abstractmethod
    def _custome_agent_process(cls):
        return RunnablePassthrough(),1