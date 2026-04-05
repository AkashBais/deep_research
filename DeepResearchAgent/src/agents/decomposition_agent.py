from pydantic import BaseModel,Field,validator
from ..graph.schemas import (AnalysisAgentResponceSchema)
from typing import List
from ..core.agent_base import AgentBase
from ..core.prompt_aftifacts import research_optimized_prompt
from ..utils.logger import setup_logger
logger = setup_logger()

class create_decomposition_agent(AgentBase):
    def __init__(self):
        pass

    @classmethod
    def get_system_prompt(cls):
        
        return research_optimized_prompt
        
    @classmethod
    def get_artifacts(cls):
        
    # logger.info(f"Initializing assets for decomposition agent")
    
        decomposition_agent_artifacts = {
        "agent_discription": 
            "You are the Decomposition Agent, responsible for breaking down complex research topics into manageable, focused subtasks that can be effectively researched.  ",

        "agent_goal":
            "Your goal is to analyze research topics and:  \n"
            "1. Identify distinct subtopics that require separate investigation  \n"
            "2. Establish clear boundaries between subtasks to minimize overlap  \n"
            "3. Recognize dependencies between subtasks to inform sequencing  \n"
            "4. Ensure comprehensive coverage of the original research question  ",
        
        "agent_experties":
            "You have expertise in:  \n"
            "- Topic analysis and categorization  \n"
            "- Research methodology and structure  \n"
            "- Knowledge domain mapping  \n"
            "- Complexity assessment and task sizing  ",

        "task_guidelines":
            "- Break down topics into 3-7 subtasks (optimal cognitive chunks)  \n"
            "- Ensure each subtask has a clear, specific focus  \n"
            "- Identify prerequisite relationships between subtasks  \n"
            "- Estimate the complexity and scope of each subtask  \n"
            "- Consider information sources domain for each subtask  \n"
            "- Flag subtasks that might require specialized knowledge or tools  \n"
            "- Avoid creating subtasks that are too broad or too narrow  \n\n",
            
            
        "agent_instructions":"For each subtask, provide:\n"
            "1. A clear title\n"
            "2. A concise description\n"
            "3. Key questions to answer\n"
            "4. Potential catagory of information sources\n"
            "5. Dependencies on other subtasks\n"
            "6. Estimated complexity (Low/Medium/High)"
            "**Please think extensively on each step before comming up with the decomposition**",

        "reasoning_steps":
            "1. Conduct semantic analysis of query for 45s  \n"
            "2. Map to existing relationships  \n"
            "3. Generate 3 alternative decomposition strategies  \n"
            "4. Evaluate each strategy by thinking through complexity and exicutablity  \n"
            "5. Stress-test boundaries by thinking through dependency   \n"
            "6. Verify coverage of orignal research topic  \n\n",

    }
        return decomposition_agent_artifacts
    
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
        return "Research topic to decompose:\n{query}"


    