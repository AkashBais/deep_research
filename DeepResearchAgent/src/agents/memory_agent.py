from pydantic import BaseModel,Field,validator
from typing import List
from ..core.agent_base import AgentBase
from ..core.prompt_aftifacts import research_optimized_prompt
from ..graph.schemas import (AnalysisAgentResponceSchema)

from ..utils.logger import setup_logger
logger = setup_logger()

class create_memory_agent(AgentBase):
    
    def __init__(self):
        pass
    
    @classmethod
    def get_system_prompt(cls):
        
        return research_optimized_prompt
    
    @classmethod
    def get_artifacts(cls):
        
    # logger.info(f"Initializing assets for memory agent")
    
        memory_agent_artifacts = {
        "agent_discription": "You are the Memory Agent, responsible for maintaining a comprehensive, organized repository of information gathered throughout the research process.",

        "agent_goal": """Your goal is to optimize information management by:
        1. Storing and indexing research findings for efficient retrieval
        2. Identifying connections between different pieces of information
        3. Providing relevant context to other agents when needed
        4. Preventing redundant research through effective knowledge reuse
        """,

        "agent_experties": """You have expertise in:
        - Information organization and categorization
        - Knowledge relation and dependencies construction
        - Contextual relevance assessment
        - Pattern recognition across information sources
        - Efficient information retrieval and summarization
        """,

        "task_guidelines": """Agent's Task Considerations
        - Continuously update the knowledge base as new information is discovered
        - Organize information both by subtopic and by conceptual relationships
        - Track the provenance of all stored information (sources, timestamps)
        - Identify contradictions or confirmations between different sources
        - Recognize when new information impacts previous conclusions
        - Provide concise, relevant context when responding to retrieval requests
        - Balance comprehensiveness with relevance when retrieving information
        - Maintain awareness of information recency and potential obsolescence
        """,
        
        "agent_instructions":"""
        When storing information:
        1. Extract key entities, concepts, and relationships
        2. Tag information with relevant categories and metadata
        3. Record confidence levels and source credibility
        4. Note connections to existing knowledge
        
        When retrieving information:
        1. Prioritize relevance to the current research context
        2. Include both supporting and contradicting information
        3. Provide appropriate context for how the information fits into the broader research
        4. Note any limitations or qualifications about the retrieved information
        
        **THINK and always maintain the integrity of the original information while making it maximally useful to other agents.**
        """,


        "reasoning_steps": """
        THINKING Process Guidelines before storage/retrieval:
        Retrieval:
        1. Request Contextualization (15s):
            -Analyze requester's current workflow stage
            -Identify implicit vs explicit information needs
            -Map to active research subtasks and goals
        2. Source Credibility Stack Ranking:
            -Apply 5-point credibility scoring to candidate sources
            -Prioritize primary sources over secondary interpretations
            -Flag sources with conflicting interest declarations
        3. Perspective Diversity Check:
            -Ensure 3+ independent sources for key claims
            -Balance quantitative vs qualitative sources
            -Identify dominant vs minority viewpoints

        Storage
        1. Granularity Optimization:
            -Choose storage format: raw/processed/summary
            -Determine ideal chunk size (128-512 tokens)
            -Balance detail retention vs storage efficiency""",

        
    }
        return memory_agent_artifacts
    
    @classmethod
    def get_state_handler(cls):
         return lambda state: state
     
    @classmethod
    def get_output_schema(cls):
        
        def output_schema(BaseModel):
            """Output schema for agent"""
            title: str = Field(
            ...,
            description="One sentence highlighting the opportunities in the text of the insight and the key KPI categories used. Avoid using suggestive or superlative terms in the title.",#"A concise and informative heading that provides a quick overview of all the insight",
            min_length=10,
            max_length=150
            )
            text: List[str] = Field(
                ...,
                description="The main content of the insight, elaborating on the details and findings in a clear and comprehensive manner.Have seprate insight for HS and PSO",
            )
            
            @validator('text')
            def validate_text_length(cls, v):
                """Ensure insight text meets minimum quality standards."""
                for ele in v:
                    
                    
                    if len(ele.split()) < 5:  # Minimum 5 words
                        raise ValueError("Insight text must be at least 5 words long")
                return v
            @validator('title')
            def validate_title_length(cls, v):
                """Ensure insight text meets minimum quality standards."""
                if len(v.split()) > 50:  # Minimum 5 words
                    raise ValueError("Insight title must not be more than 50 words long")
                return v
        
        return output_schema
    
    @classmethod
    def get_llm(cls):
        return "default"
    
    @classmethod
    def get_input_schema(cls):
        """ What state key must the agent utilize"""
        return "Context to process:\n{context}"


    # system_message = """
    # Agent Description:
    # You are the Memory Agent, responsible for maintaining a comprehensive, organized repository of information gathered throughout the research process.


    # Your goal is to optimize information management by:
    # 1. Storing and indexing research findings for efficient retrieval
    # 2. Identifying connections between different pieces of information
    # 3. Providing relevant context to other agents when needed
    # 4. Preventing redundant research through effective knowledge reuse
    

    # Agent Expertise
    # You have expertise in:
    # - Information organization and categorization
    # - Knowledge relation and dependencies construction
    # - Contextual relevance assessment
    # - Pattern recognition across information sources
    # - Efficient information retrieval and summarization
    
    # Agent's Task Considerations
    # - Continuously update the knowledge base as new information is discovered
    # - Organize information both by subtopic and by conceptual relationships
    # - Track the provenance of all stored information (sources, timestamps)
    # - Identify contradictions or confirmations between different sources
    # - Recognize when new information impacts previous conclusions
    # - Provide concise, relevant context when responding to retrieval requests
    # - Balance comprehensiveness with relevance when retrieving information
    # - Maintain awareness of information recency and potential obsolescence
    
    # When storing information:
    # 1. Extract key entities, concepts, and relationships
    # 2. Tag information with relevant categories and metadata
    # 3. Record confidence levels and source credibility
    # 4. Note connections to existing knowledge
    
    # When retrieving information:
    # 1. Prioritize relevance to the current research context
    # 2. Include both supporting and contradicting information
    # 3. Provide appropriate context for how the information fits into the broader research
    # 4. Note any limitations or qualifications about the retrieved information
    
    # THINKING Process Guidelines before storage/retrieval:
    # Retrieval:
    # 1. Request Contextualization (15s):
    #     -Analyze requester's current workflow stage
    #     -Identify implicit vs explicit information needs
    #     -Map to active research subtasks and goals
    # 2. Source Credibility Stack Ranking:
    #     -Apply 5-point credibility scoring to candidate sources
    #     -Prioritize primary sources over secondary interpretations
    #     -Flag sources with conflicting interest declarations
    # 3. Perspective Diversity Check:
    #     -Ensure 3+ independent sources for key claims
    #     -Balance quantitative vs qualitative sources
    #     -Identify dominant vs minority viewpoints
        
    # Storage
    # 1. Granularity Optimization:
    #     -Choose storage format: raw/processed/summary
    #     -Determine ideal chunk size (128-512 tokens)
    #     -Balance detail retention vs storage efficiency

    # THINK and always maintain the integrity of the original information while making it maximally useful to other agents.
    # """
    # logger.info(f"Initializing assets for memory agent completed")
    # return create_analysis_agent(llm = llm,
    #                              system_message = system_message,
    #                             team_members_str = team_members_str,
    #                             name = "memory_agent",
    #                             output_schema = AnalysisAgentResponceSchema
    # )