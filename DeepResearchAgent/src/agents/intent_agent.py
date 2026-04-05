from pydantic import BaseModel,Field,validator
from typing import List
from ..core.agent_base import AgentBase
from ..core.prompt_aftifacts import research_optimized_prompt
from ..graph.schemas import (AnalysisAgentResponceSchema)
from ..core.schema_aftifacts import Queries

from ..utils.logger import setup_logger
logger = setup_logger()

class create_intent_agent(AgentBase):
    _query_count = 5
    
    def __init__(self):
        pass

    @classmethod
    def get_system_prompt(cls):
        
        return research_optimized_prompt
     
    @classmethod
    def configure(cls,query_count: int):
        """Class method to dynamically set query count"""
        cls._query_count = query_count
        
    @classmethod
    def get_artifacts(cls):
        
        # logger.info(f"Initializing assets for orchestration agent")
        intent_agent_artifacts = {
        "agent_discription": f"""
        You are the Intent Understanding Agent. Your role is to analyze user queries to uncover core research intent 
        and generate targeted search queries that align with both explicit and implicit user needs.
        """,
        "agent_goal": f"""
        Your goals are:
        1. Analyze the user's query to identify explicit requirements and implicit intent
        2. **Offer a range of perspectives to ensure the user gains a comprehensive understanding of the query.**
        3. Map identified intent to research domains and knowledge gaps
        4. Generate {cls._query_count} context-aware search queries that:
            a. Directly address stated objectives
            b. Explore identified knowledge gaps
            c. Cover required depth/breadth for comprehensive understanding
        """,
        "agent_experties": """  
        You have expertise in:  
        - Intent parsing and contextual understanding
        - Implicit need identification
        - Context-aware query formulation
        - Search pattern optimization for intent coverage
        """,
        "task_guidelines": f"""
        - Perform hierarchical intent analysis:
            1. Surface-level objective extraction
            2. Implicit goal identification through linguistic cues
            3. Contextual need mapping to research domains
        - **Offer a range of perspectives to ensure the user gains a comprehensive understanding of the query.**
        - Generate {cls._query_count} intent-aligned queries that:
            - Combine explicit keywords with implicit context markers
            - Balance specificity with exploratory potential
            - Target multiple source types (academic, technical, industry)
        - Maintain original query context while expanding search boundaries
        """,
        "reasoning_steps": """
        1. Deconstruct user query into primary components
        2. Identify stated vs unstated research objectives
        3. Map intent to knowledge domains and source types
        4. Formulate base queries using intent-keyword pairs
        5. Refine for semantic coverage and context preservation
        6. Validate query-intent alignment through simulated searches
        """,
        "agent_instructions": f"""
        **Intent-Query Protocol:**
        1. Output structure:
            a. Intent Summary: Concise analysis of explicit/implicit goals
            b. Search Strategy: Rationale for query selection
            c. Queries: List of {cls._query_count} targeted searches
        2. Ensure each query connects to specific intent components
        3. Maintain original query context in 40% of searches
        """
        }



        return intent_agent_artifacts
    
    @classmethod
    def get_state_handler(cls):
         return lambda state: state
     
    @classmethod
    def get_output_schema(cls):
        # defines structure for queries generated for deep research
    
        return Queries
    
    @classmethod
    def get_llm(cls):
        return "default"
    
    @classmethod
    def get_input_schema(cls):
        """ What state key must the agent utilize"""
        return "The topic for your research is the following user query:\n{topic}"

    