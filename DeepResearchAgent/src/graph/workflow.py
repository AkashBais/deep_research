
from typing import Any
from langgraph.graph import StateGraph, START, END
from .nodes import (intent_node,
                    section_research_node,
                    section_research_synthesis_node,
                    format_research,
                    genrate_final_report,
                    compile_final_report,
                    critique_node)

from .state import (
    ReportState,
    SectionState,
    ReportStateInput,
    ReportStateOutput,
)

from .routers import (section_research_synthesis_router,parallalize_section_research,parallalize_section_writing)
from ..core.agent_factory import AgentFactory
from ..utils.utils import create_generic_async_handler
from ..utils.logger import setup_logger
logger = setup_logger()

class graph():
    
    def __init__(self,
                 llm:Any ,
                 agent_catalogue: dict):
        
        self.llm_factory = {"default":llm}
        
        self.agent_catalogue = agent_catalogue
        self.agents = self._init_agents()
        self._init_graph()
        
    def _init_agent_factory(self):
        
        
        logger.info("Initializing agent factory")
        self.factory = AgentFactory(llm_factory = self.llm_factory,
                     agents = self.agent_catalogue)
        
    def _init_agents(self):
        
        self._init_agent_factory()
        logger.info("Initializing agent")
        agents = {}
        # logger.info(f"agent_catalogue: {self.agent_catalogue.keys()}")
        for key in self.agent_catalogue.keys():
            logger.info(f"Initializing {key} agent")
            agents[key] = self.factory.create_agent(agent_type = key)

        
        return agents
    
    def _init_section_research_graph(self):
        self.section_research = StateGraph(SectionState)
        
        self.section_research.add_node("section_research_agent",
                                create_generic_async_handler(
                                    func = section_research_node,
                                    section_planning_agent = self.agents["section_planning_agent"],)
                               )
        
        self.section_research.add_node("section_research_synthesis_agent",
                                create_generic_async_handler(
                                    func = section_research_synthesis_node,
                                    section_writing_agent = self.agents["section_research_synthesis_agent"],)
                               )
        
        self.section_research.add_node("critique_agent",
                                create_generic_async_handler(
                                    func = critique_node,
                                    critique_agent = self.agents["critique_agent"],)
                               )
        
        self.section_research.add_edge(START,"section_research_agent")
        self.section_research.add_edge('section_research_agent',"section_research_synthesis_agent")
        self.section_research.add_edge('section_research_synthesis_agent',"critique_agent")
        self.section_research.add_conditional_edges(
            "critique_agent",
            section_research_synthesis_router,
            {"section_research_agent":"section_research_agent",
             "END":END,
             }
        )

        return self.section_research.compile()
    
    
    
    def _init_graph(self):
        
        self.master_workflow = StateGraph(ReportState, input=ReportStateInput)#, output=ReportStateOutput)
        logger.info("Initializing graph nodes")
        self.master_workflow.add_node("intent_node",
                                create_generic_async_handler(
                                    func = intent_node,
                                    intent_agent = self.agents["intent_agent"],
                                    report_planning_agent = self.agents["report_planning_agent"])
                               )
        
        self.master_workflow.add_node("section_research_node",self._init_section_research_graph())
        
        self.master_workflow.add_node("research_format_node",
                                create_generic_async_handler(
                                    func = format_research)
                               )
        
        self.master_workflow.add_node("final_repoprt_genration_node",
                                create_generic_async_handler(
                                    func = genrate_final_report,
                                    report_writing_agent = self.agents["report_writing_agent"],)
                               )
        
        self.master_workflow.add_node("final_repoprt_compilation_node",
                                compile_final_report
                               )
        

        
        logger.info("Initializing graph edges")
        self.master_workflow.add_edge(START,"intent_node")
        
        self.master_workflow.add_conditional_edges(
            "intent_node",
            parallalize_section_research,
            ["section_research_node"]
        )
        
        self.master_workflow.add_edge("section_research_node","research_format_node")
        
        self.master_workflow.add_conditional_edges(
            "research_format_node",
            parallalize_section_writing,
            ["final_repoprt_genration_node"]
        )
        
        self.master_workflow.add_edge("final_repoprt_genration_node","final_repoprt_compilation_node")

            
        self.master_workflow.add_edge("final_repoprt_compilation_node",END)
        
        self.graph = self.master_workflow.compile()
        
    def get_graph(self):
        return self.graph