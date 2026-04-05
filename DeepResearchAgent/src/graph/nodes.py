from ..utils.artifacts import AnalysisStatus
import asyncio
import math                                                                     
from async_timeout import timeout
from .state import ReportState, SectionState
from ..utils.logger import setup_logger
from .state import IntermidiateTaskFormulationNode,IntermidiateSectionResearchNode,IntermidiateSectionCritiquehNode
from ..utils.utils import search_web, format_search_results, format_sections
from typing import Any
import os

logger = setup_logger()



# _research_sem = asyncio.Semaphore(os.environ["MAX_CONCURRENT_RESEARCH"])                     
# _writing_sem  = asyncio.Semaphore(os.environ["MAX_CONCURRENT_WRITING"])         

_research_sem = asyncio.Semaphore(int(os.environ.get("MAX_CONCURRENT_RESEARCH", 2)))
_writing_sem  = asyncio.Semaphore(int(os.environ.get("MAX_CONCURRENT_WRITING",  4)))
# ─────────────────────────────────────────────────────────────────────────────


async def intent_node(
                        state: ReportState,
                        intent_agent,
                        report_planning_agent,
                            )-> dict:
    
    logger.info(f"Running: task_formulation")
    try:
        result_search_queries = await intent_agent.ainvoke(state)
        
        valid_search_results = await search_web(search_queries = result_search_queries.queries,
                                          max_results = 2,
                                          include_raw_content = False)
        
        
        if not valid_search_results:
            source = "Search did not fetch any results"
        else:
            source =  format_search_results(search_results = valid_search_results,
                                            include_raw_content = False)
        
        logger.info(f"Running: task_formulation with search results")
        logger.info(f"state object: {state}")
        research_plan = await report_planning_agent.ainvoke(
            IntermidiateTaskFormulationNode(topic = state["topic"], 
                                            intent_summary = result_search_queries.intent_summary, 
                                            search_context = source)
                                                                )
        logger.info(f"state object: {research_plan.sections}")
        # state.status.append({f"task_formulation" :AnalysisStatus.SUCCESS})  
        logger.info(f"Completed node: task_formulation_node")
        return {"sections": research_plan.sections, 'status' : {f"task_formulation" :AnalysisStatus.SUCCESS}  }
        
    
    except Exception as e:
        
        raise e
        
    finally:
        pass
    
async def section_research_node(
                        state: SectionState,
                        section_planning_agent,
                         ) -> dict:
    logger.info(f"Running node: section_research_node")
    async with _research_sem:                                                   
        logger.info(f"section_research_node acquired slot for: {state['section'].name}")  
        try:
            
            research_plan = await section_planning_agent.ainvoke(state)  
            
            research_tasks = []
            for step in research_plan.section_research_plan:
                try:
                    research_tasks.append(
                        search_web(search_queries = step.step_search_queries,
                                                max_results = 2,
                                                include_raw_content = False,
                                                )
                    )
                except Exception as e:
                    raise e
                    # print(f"Error creating search task for query '{step.individual_step}': {e}")
                    continue            
                
                
                
            research_results = await asyncio.gather(*research_tasks , return_exceptions=True)
            
            valid_research_results = [result for result in research_results if not isinstance(result, Exception)]
            
            # logger.info(f"{state['section'].name} node search result len: {len(valid_research_results[0])}")
            # logger.info(f"{state['section'].name} node search result: {str(valid_research_results[0])[:500]}")
            if not valid_research_results:
                source = "Search did not fetch any results"
            else:
                source =  format_search_results(search_results = valid_research_results,
                                                include_raw_content = False)
                
            logger.info(f"Completed node: {state['section'].name}")
            # logger.info(f"{state['section'].name} node formated result len: {len(source)}")
            # logger.info(f"{state['section'].name} node formated result: {source[:500]}")
            return {'source_str':source, 'section_plan': [research_plan]}
        
        except Exception as e:
            raise e
            # return {'source_str':"Error in performing research for the section", 'section_plan': None}
            # raise e
            
        finally:
            pass
    
async def section_research_synthesis_node(
                        state: SectionState,
                        section_writing_agent,
                         ) -> dict:
    logger.info(f"Running node: section_research_synthesis_node")
    async with _research_sem:                                                   
        logger.info(f"section_research_synthesis_node acquired slot for: {state['section'].name}")  
        try:
                
            # #logger.info(f"section_research_node debug for {state['section'].name} : {state['source_str']}")
            
            
            model_input = IntermidiateSectionResearchNode(
                    subtasks = state["section"].name, 
                    description = state["section"].description, 
                    success_criteria = state["section"].success_criteria, 
                    research = state["source_str"],
                )
            
            # logger.info(f"{model_input['subtasks']} research synthesis: {model_input['research'][:500]}")
            
            section_draft = await section_writing_agent.ainvoke(
               model_input
            )
            
            # logger.info(f"{section_draft.name} completed research synthesis: {section_draft.content[:500]}")
            
            # if section_draft.content:
            #     logger.info(f"{section_draft.name} completed research synthesis: {section_draft.content[:500]}")
            logger.info(f"Completed node: section_research_synthesis_node for {state['section'].name}")
            return {'completed_sections': [section_draft]}
        
        except Exception as e:
            raise e
            # return {'completed_sections':"Error in performing research for the section"}
            # raise e
            
        finally:
            pass
    
async def format_research(state: ReportState) -> dict:
    """ Gather completed sections from research and format them as context for writing the final sections """


    # if len(state['completed_sections']) == len([section for section in state['sections'] if section.research]):
    logger.info(f"Running node: format_research")
        # List of completed sections
    
    completed_sections = state["completed_sections"]
    # for ele in completed_sections:
        # logger.info(f"Formating research with section: {ele.name}")
        # logger.info(f"Formating research with section content: {ele.content[:500]}")
    # Format completed section to str to use as context for final sections
    completed_report_sections = format_sections(completed_sections)


    logger.info(f"Completed node: format_research")
    return {"report_sections_from_research": completed_report_sections}


async def genrate_final_report(
                        state: SectionState,
                        report_writing_agent,
                        )-> dict:
    
    logger.info(f"Running node: genrate_final_report for {state['section'].name}")
    async with _writing_sem:                                                    
        logger.info(f"genrate_final_report acquired slot for: {state['section'].name}")  
        
        section_report = await report_writing_agent.ainvoke(
                    IntermidiateSectionResearchNode(
                    subtasks = state["section"].name, 
                    description = state["section"].description, 
                    success_criteria = state["section"].success_criteria, 
                    research = state["report_sections_from_research"],
                )
                                     )
        
        logger.info(f"Completed node: genrate_final_report for {section_report.name}")
        return {'completed_sections' : [section_report]}


def compile_final_report(state: ReportState):
    """ Compile the final report """


    logger.info(f"Running node: compile_final_report")
    # Get sections
    sections = state["sections"]
    completed_sections = {s.name: s.content for s in state["completed_sections"]}


    #logger.info(f"sections: {[s.name for s in sections]}")
    
    #logger.info(f"completed_sections: {[key for key,val in completed_sections.items() if len(val) > 5]}")


    # Update sections with completed content while maintaining original order
    for section in sections:
        section.content = completed_sections[section.name]


    # Compile final report
    all_sections = "\n\n".join([s.content for s in sections])
    # Escape unescaped $ symbols to display properly in Markdown
    formatted_sections = all_sections.replace("\\$", "TEMP_PLACEHOLDER")  # Temporarily mark already escaped $
    formatted_sections = formatted_sections.replace("$", "\\$")  # Escape all $
    formatted_sections = formatted_sections.replace("TEMP_PLACEHOLDER", "\\$")  # Restore originally escaped $


    logger.info(f"Completed node: compile_final_report")
    # Now escaped_sections contains the properly escaped Markdown text
    return {"final_report": formatted_sections}


async def critique_node(state:SectionState,
                        critique_agent:Any):
    
    logger.info(f"Running node: critique_node")
    
    if "critique_count" not in state.keys():
        state['critique_count'] = 0
    
    for section in state["completed_sections"]:
        critique_content = f"""Topic to critique:\n
                                {section.name}\n
                                Brief description of the topic to critique:\n
                                {section.description}\n
                                Success criteria basis on which to critique:\n
                                {section.success_criteria}\n
                                Content to critique:\n
                                {section.content}\n"""
    critique = await critique_agent.ainvoke(
        IntermidiateSectionCritiquehNode(critique_content= critique_content)
                           ) 
    logger.info(f"Completed node: critique_node: {state['section'].name}")
    
    # if not state['completed_sections'][0].content:
    #     logger.info(f"{state['completed_sections'][0].name} completed sections content in critique: {state['completed_sections'][0].content[:500]}")
    
    # logger.info(f"{state['completed_sections'][0].name} completed_sections critique: {critique.content[:500]}")
    return {'critique_count':state['critique_count'] + 1, 'critique' : critique}
    # return {'critique_count':state['critique_count'] + 1, 'critique' : critique,'completed_sections': state['completed_sections']}