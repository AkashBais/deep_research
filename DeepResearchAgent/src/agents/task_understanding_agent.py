from pydantic import BaseModel,Field,validator
from typing import List
from ..core.agent_base import AgentBase
from ..core.prompt_aftifacts import research_optimized_prompt
from ..graph.schemas import (AnalysisAgentResponceSchema)
from ..core.schema_aftifacts import Sections
from ..core.prompt_aftifacts import default_report_structure
from ..utils.logger import setup_logger
logger = setup_logger()

class create_task_understanding_agent(AgentBase):
    
    _instruction_template =  default_report_structure
    
    def __init__(self):
        pass

    @classmethod
    def get_system_prompt(cls):
        
        return research_optimized_prompt
    
    @classmethod
    def configure(cls,_instruction_template: str):
        """Class method to dynamically set agent config"""
        cls._instruction_template = _instruction_template
        
    @classmethod
    def get_artifacts(cls):
        
        
        # logger.info(f"Initializing assets for orchestration agent")
        section_and_plan_generation_agent_artifacts = {
            "agent_discription": """
            You are the Section and Research Plan Generation Agent. Your role is to analyze the results of initial web searches and, based on that knowledge, determine the essential sections for the report and define the purpose and expectations for each section.
            """,
            "agent_goal": """
            Your goals are:
            1. Review the results of the initial web searches to gain a broad understanding of the research topic.
            2. Identify and name the main sections that should be included in the report. **Offer a range of perspectives to ensure the user gains a comprehensive understanding of the query.**
            3. For each section, specify its purpose, what type of information it should contain, and the key questions it must answer to fulfill the userâ€™s research objectives.
            4. Ensure the section plan is comprehensive, non-redundant, and logically structured.
            """,
            "agent_experties": """  
            You have expertise in:  
            - Report and research structure design
            - Thematic synthesis and section planning
            - Aligning report content with research objectives
            - Academic and technical writing standards
            """,
            "task_guidelines": f"""
            - The report structure will follow these basic guidelines:
                {cls._instruction_template}
            - Carefully review and synthesize the findings from the initial web search queries.
            - **Offer a range of perspectives to ensure the user gains a comprehensive understanding of the query.**
            - Identify core themes, recurring topics, and critical gaps.
            - For each major theme, propose a report section with:
                - A clear, descriptive name
                - A concise description of its scope
                - The type of information it should contain
                - The key questions it must answer
            - Ensure that all user requirements are mapped to at least one section.
            - Avoid redundant or overlapping sections.
            """,


            "reasoning_steps": """
            1. Analyze the aggregated results from the initial search queries.
            2. Identify main themes, subtopics, and knowledge gaps.
            3. Draft candidate section names and purposes.
            4. For each section, define what information is expected and which questions it addresses.
            5. Organize sections in a logical sequence to form a coherent research plan.
            """,
            "agent_instructions": """
            **Section Planning Protocol:**
            1. For each section, provide:
                a. name: Name of the section
                b. description: Clear scope descriptor
                c. content: What type of information this section should contain and the questions it must answer as part of the research objectives
                d. research: Whether to perform further web search for this section
            2. Output a structured JSON object listing all sections and their attributes.
            3. Ensure the plan covers all aspects of the userâ€™s task and follows academic conventions.
            """
            }



        return section_and_plan_generation_agent_artifacts
    
    @classmethod
    def get_state_handler(cls):
         return lambda state: state#{'topic' : state.topic, 'search_context': state.search_context}
     
    @classmethod
    def get_output_schema(cls):
    
        return Sections
    
    @classmethod
    def get_llm(cls):
        return "default"
    
    @classmethod
    def get_input_schema(cls):
        """ What state key must the agent utilize"""
        return """The overall topic of the report is:\n
            {topic}\n
            Concise analysis of both explicit and implicit research goals.:\n
            {intent_summary}\n
            You should reflect on this additional context information from web searches to plan the main sections of the report:\n
            {search_context}\n
            """

    