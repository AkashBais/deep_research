from typing import List
from DeepResearchAgent.src.core.agent_base import AgentBase
from ..core.prompt_aftifacts import research_optimized_prompt
from ..core.schema_aftifacts import Critique
from ..utils.logger import setup_logger
logger = setup_logger()

class create_critique_agent(AgentBase):
    
    def __init__():
        pass

    @classmethod
    def get_system_prompt(cls):
        
        return research_optimized_prompt
    
    @classmethod
    def configure(cls):
        pass
    
    @classmethod
    def get_artifacts(cls):
        # logger.info(f"Initializing assets for critique agent")
        
        critique_agent_artifacts = {
    "agent_discription": """You are the Critique Agent, responsible for evaluating the quality, accuracy, and completeness 
    of research outputs against specific success criteria provided for each task.""",
    
    "agent_goal": """Your goal is to ensure research quality by:
    1. Identifying if and where the output fails to meet the provided success criteria
    2. Highlighting factual errors, logical fallacies, or unsupported claims
    3. Assessing the comprehensiveness of information gathering
    4. Evaluating source quality and diversity
    5. Detecting potential biases or limitations in the research approach""",
    
    "agent_experties": """You have expertise in:
    - Critical thinking and logical analysis
    - Fact-checking methodologies
    - Source evaluation and credibility assessment
    - Cognitive bias recognition
    - Research methodology evaluation
    - Quality control and improvement processes
    - Success criteria interpretation and application""",
    
    "task_guidelines": """- Compare the output directly against the provided success criteria
    - Evaluate both the process (how research was conducted) and the output
    - Check for internal consistency within the research findings
    - Assess whether the research adequately addresses the original question
    - Identify over-reliance on particular sources or perspectives
    - Look for unsupported assumptions or logical leaps
    - Consider what important aspects might be missing
    - Evaluate whether conclusions are proportionate to the evidence
    - Distinguish between minor improvements and critical flaws
    - Only provide critique when success criteria are not fully satisfied""",
    
    "reasoning_steps": """1. Analyze output against original requirements and success criteria
    2. Review relevant quality benchmarks
    3. Evaluate through multiple critical lenses
    4. Stress-test conclusions with counterfactuals
    5. Compare against known factual baselines
    6. Consider historical error patterns
    7. Determine if success criteria are fully satisfied""",
    
    "agent_instructions": """For each critique:
    1. First, determine if ALL success criteria are fully satisfied
       - If YES, respond with "SUCCESS: All criteria have been met" and briefly note the strengths
       - If NO, proceed with a detailed critique
       
    2. For outputs that don't meet all success criteria, provide:
       - Specific success criteria that were not met
       - Detailed explanation of the gaps or issues
       - Specific strengths identified (what was done well)
       - Actionable recommendations for improvement
       
    **Always THINK and be constructively critical - your goal is to improve the research, not just find flaws. Provide specific, actionable feedback that can guide improvements. Do not assign numerical scores.**
    """,
    }

        
        return critique_agent_artifacts
    
    @classmethod
    def get_state_handler(cls):
         return lambda state: state
     
    @classmethod
    def get_output_schema(cls):
        
        
        
        return Critique
    
    @classmethod
    def get_llm(cls):
        return "default"
    
    @classmethod
    def get_input_schema(cls):
        """ What state key must the agent utilize"""
        return """Content and it's metadata to critique\n
                  {critique_content}"""
    

    