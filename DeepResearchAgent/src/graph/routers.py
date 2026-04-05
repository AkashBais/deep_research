from .state import SectionState
from langgraph.constants import Send
from ..utils.logger import setup_logger

logger = setup_logger()
# def start_node_router(state:AgenticAIState) -> AgenticAIState:
    
#     if state.execution in ["ALL"]:
#         return ["Prescription_based_analysis_agent","Volume_based_analysis_agent","Days_on_therapy_based_analysis_agent","Fallback_agent"]
    
#     if state.execution in ["PRESCRIPTION"]:
#         return "Prescription_based_analysis_agent"
#     if state.execution in ["VOLUME"]:
#         return "Volume_based_analysis_agent"
#     if state.execution in ["THERAPY"]:
#         return "Days_on_therapy_based_analysis_agent"
    
def section_research_synthesis_router(state:SectionState) -> str:
    
    if 'critique' not in state.keys():
        logger.info("Returning to section_research_agent as critique not in keys")
        return "section_research_agent"
    
    elif state['critique'].needs_revision and state['critique_count']< 0:
        logger.info(f"Returning to section_research_agent as needs_revision: {state['critique'].needs_revision} OR critique_count: {state['critique_count']}")
        return "section_research_agent"
    
    return "END"

def parallalize_section_research(state) -> str:
    logger.info(f"parallalize_section_research: {state.keys()}")
    return [
        Send("section_research_node",
             {"section": section})
                 for section in state["sections"]
                    if section.research
    ]
    
def parallalize_section_writing(state) -> str:
    
    return [
        Send("final_repoprt_genration_node",
             {"section": section, "report_sections_from_research": state["report_sections_from_research"]})
                 for section in state["sections"]
                    if not section.research
    ]