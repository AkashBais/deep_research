from typing import Dict,List,Any,Annotated, TypedDict
from ..utils.artifacts import AnalysisStatus
from pydantic import BaseModel
from langchain_core.messages.base import BaseMessage
import operator
from ..core.schema_aftifacts import Section,SectionPlan
# def replace_reducer(_,new_value):
#     """ Replaces with new values """
#     return new_value

# class AgenticAIState(BaseModel):
#     """State management for the analysis workflow"""

#     current_execution:Annotated[str,replace_reducer] = Field(default_factory=str)
#     current_task:Annotated[str,replace_reducer] = Field(default_factory=str)
#     current_task_description:Annotated[str,replace_reducer] = Field(default_factory=str)
    
#     messages:Annotated[List[BaseMessage],operator.add] = [BaseMessage(content = "")]
    
#     task_context:Annotated[List[BaseMessage],operator.add] = [BaseMessage(content = "")]
    
#     errors: Annotated[Dict[str,Any],operator.or_] = Field(default_factory=dict)
#     execution_status: Annotated[Dict[str,AnalysisStatus],operator.or_]

# consists of input topic and output report generated
class ReportStateInput(TypedDict):
    topic: str # Report topic

class ReportStateOutput(TypedDict):
    final_report: str # Final report

# overall agent state which will be passed and updated in nodes in the graph
class ReportState(TypedDict):
    topic: str # Report topic
    sections: list[Section] # List of report sections
    status: Annotated[Dict[str,str], operator.or_]
    section_plans: list[SectionPlan] # List of section researh plan 
    completed_sections: Annotated[list[Section], operator.add] # Send() API
    report_sections_from_research: str # completed sections to write final sections
    final_report: str # Final report

# defines the key structure for sections written using the agent 
class SectionState(TypedDict):
    section: Section # Report section
    section_plans: list[SectionPlan] # List of section researh plan 
    source_str: str#Annotated[str, operator.add]#str # String of formatted source content from web search
    critique:Any 
    critique_count:int
    report_sections_from_research: str # completed sections to write final sections
    completed_sections: Annotated[list[Section], operator.add] #list[Section, operator.add] # Final key in outer state for Send() API

class SectionOutputState(TypedDict):
    completed_sections: list[Section] # Final key in outer state for Send() API   
    
class IntermidiateTaskFormulationNode(TypedDict):
    
    topic: str 
    intent_summary: str 
    search_context: str 
    
class IntermidiateSectionResearchNode(TypedDict):
    
    subtasks: str 
    description: str 
    success_criteria: str 
    research: str
    
class IntermidiateSectionCritiquehNode(TypedDict):
    
    critique_content:str
    
# class IntermidiateSectionWritingNode(TypedDict):
    
#     sections: list[Section] 
#     report_sections_from_research: str
    
    
# # consists of input topic and output report generated
# class ReportStateInput(BaseModel):
#     topic: str = Field(...,description = "The topic of research as requested by user",default_factory=str)

# class ReportStateOutput(BaseModel):
#     final_report: str = Field(...,description = "Final report",default_factory=str) 

# # overall agent state which will be passed and updated in nodes in the graph
# class ReportState(BaseModel):
#     topic: str = Field(...,description = "The topic of research as requested by user",default_factory=str)
#     sections: list[Section] = Field(...,description = "List of sections to be explored and included in the research report",default_factory=list)
#     completed_sections: Annotated[list, operator.add] = Field(...,description = "Sections that are finished with web research",default_factory=list)
#     report_sections_from_research: str = Field(...,description = "Completed section research to write final sections",default_factory=str) 
#     final_report: str = Field(...,description = "Final report",default_factory=str) 

# # defines the key structure for sections written using the agent 
# class SectionState(BaseModel):
#     section: Section = Field(...,description = "List of sections to be explored and included in the research report",default_factory=Section)
#     search_queries: list[SearchQuery] = Field(...,description = "List of search queries",default_factory=list)
#     source_str: str = Field(...,description = "String of formated research content from web search",default_factory=str)
#     report_sections_from_research: str = Field(...,description = "Completed section research to write final sections",default_factory=str)
#     completed_sections: list[Section] = Field(...,description = "Completed section research to write final sections",default_factory=list)

# class SectionOutputState(BaseModel):
#     completed_sections: list[Section] # Final key in outer state for Send() API   
    
# class IntermidiateTaskFormulationNode(BaseModel):
    
#     topic: str = Field(...,description = "The topic of research as requested by user")
#     intent_summary: str = Field(..., description = "Concise analysis of both explicit and implicit research goals.")
#     search_context: str = Field(...,description = "The primary web search results on the research topic")
    
# from typing import Annotated, List, Dict, Any, Optional
# from pydantic import BaseModel, Field
# from langchain_core.messages import BaseMessage
# from langchain_core.runnables import ConfigurableFieldSpec

# class ResearchStatus(BaseModel):
#     IN_PROGRESS: str = "in_progress"
#     COMPLETED: str = "completed"
#     FAILED: str = "failed"
#     NEEDS_REVISION: str = "needs_revision"

# class AgenticAIState(BaseModel):
#     """Comprehensive state management for deep research workflows"""
    
#     # Core Execution Tracking
#     current_phase: Annotated[str, replace_reducer] = Field(
#         default="init",
#         description="Current research phase: decomposition|planning|execution|critique|reporting"
#     )
#     phase_iteration: Annotated[int, replace_reducer] = Field(
#         default=0,
#         description="Iteration count within current phase"
#     )
    
#     # Context Management
#     short_term_memory: Annotated[List[BaseMessage], operator.add] = Field(
#         default_factory=list,
#         description="Recent context window (last 3-5 steps)"
#     )
#     long_term_memory_refs: Annotated[List[str], operator.add] = Field(
#         default_factory=list,
#         description="Pointers to memory agent's knowledge graph"
#     )
    
#     # Research Artifacts
#     subtasks: Annotated[List[Dict], operator.add] = Field(
#         default_factory=list,
#         description="Decomposed research subtasks with metadata"
#     )
#     research_plan: Annotated[Dict, replace_reducer] = Field(
#         default_factory=dict,
#         description="Detailed execution plan with dependencies"
#     )
#     collected_evidence: Annotated[List[Dict], operator.add] = Field(
#         default_factory=list,
#         description="Raw research materials with source metadata"
#     )
    
#     # Validation & Quality Control
#     validation_results: Annotated[Dict[str, Any], operator.or_] = Field(
#         default_factory=dict,
#         description="Critique agent's evaluation metrics"
#     )
#     confidence_scores: Annotated[Dict[str, float], operator.or_] = Field(
#         default_factory=dict,
#         description="Confidence levels for key findings 0-1 scale"
#     )
    
#     # Versioning & Audit
#     research_snapshots: Annotated[List[Dict], operator.add] = Field(
#         default_factory=list,
#         description="Versioned research states for rollback"
#     )
#     audit_trail: Annotated[List[Dict], operator.add] = Field(
#         default_factory=list,
#         description="Immutable record of all actions/decisions"
#     )
    
#     # Multi-Agent Coordination
#     agent_assignments: Annotated[Dict[str, str], operator.or_] = Field(
#         default_factory=dict,
#         description="Map of subtasks to responsible agents"
#     )
#     inter_agent_messages: Annotated[List[Dict], operator.add] = Field(
#         default_factory=list,
#         description="Agent-to-agent communication records"
#     )
    
#     # Resource Management
#     token_usage: Annotated[Dict[str, int], operator.or_] = Field(
#         default_factory=dict,
#         description="LLM token consumption by phase"
#     )
#     api_calls: Annotated[List[Dict], operator.add] = Field(
#         default_factory=list,
#         description="External service usage log"
#     )
    
#     # Error Handling
#     recovery_state: Annotated[Optional[Dict], replace_reducer] = Field(
#         default=None,
#         description="State snapshot for error recovery"
#     )