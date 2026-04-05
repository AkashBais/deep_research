# """
# Flat Python script converted from Jupyter notebook.
# Each code cell is appended sequentially; outputs are omitted.
# """

# # ---- Cell 1 ----
# from dotenv import load_dotenv
# load_dotenv()

# # ---- Cell 2 ----
# from IPython.display import Markdown, display
# from DeepResearchAgent.src.utils.init_llm import InitLlm
# from DeepResearchAgent.src.graph.workflow import graph
# # from DeepResearchAgent.src.utils.init_llm import InitLlm

# llm = InitLlm(model = "llama3-70b-8192").get_llm(temperature = 0,
#                                                      max_tokens = None,
#                                                      timeout = None,
#                                                      max_retries = 2)

# # ---- Cell 3 ----
# from DeepResearchAgent.src.agents import (create_critique_agent,
#                                           create_intent_agent,
#                                           create_report_writing_agent,
#                                           create_task_understanding_agent,
#                                           create_section_writing_agent, 
#                                           create_planning_agent)
# agent_catalogue ={
    
#     "intent_agent": create_intent_agent,
#     "report_planning_agent": create_task_understanding_agent,
#     "section_planning_agent" : create_planning_agent,
#     "section_research_synthesis_agent": create_section_writing_agent,
#     "critique_agent" : create_critique_agent,
#     "report_writing_agent": create_report_writing_agent,   
# }

# # ---- Cell 4 ----
# graph_obj = graph(llm = llm,
#       agent_catalogue = agent_catalogue)

# # ---- Cell 5 ----
# graph = graph_obj.get_graph()

# # ---- Cell 6 ----
# result = await graph.ainvoke({"topic":"What is the best framework to work with LLMs?"})

# # ---- Cell 7 ----

# display(Markdown(result['final_report']))

# # ---- Cell 8 ----
# result = await graph.ainvoke({"topic":"Can you teach me how to make butter chicken?"})

# # ---- Cell 9 ----
# from IPython.display import Markdown, display
# display(Markdown(result['final_report']))




"""
Flat Python script converted from Jupyter notebook.
Provides a main entrypoint that takes a user question
and returns the markdown answer.
"""

import asyncio
from dotenv import load_dotenv


# ---- Init environment ----
load_dotenv()


from DeepResearchAgent.src.utils.init_llm import InitLlm
from DeepResearchAgent.src.graph.workflow import graph
from DeepResearchAgent.src.agents import (
    create_critique_agent,
    create_intent_agent,
    create_report_writing_agent,
    create_task_understanding_agent,
    create_section_writing_agent,
    create_planning_agent,
)


# llama-3.1-8b-instant
# llama-3.3-70b-versatile
# qwen/qwen3-32b
# ---- Init LLM ----
llm = InitLlm(model='llama-3.3-70b-versatile').get_llm(
    temperature=0,
    max_tokens=2048,
    timeout=None,
    max_retries=2,
)

# ---- Build agent catalogue ----
agent_catalogue = {
    "intent_agent": create_intent_agent,
    "report_planning_agent": create_task_understanding_agent,
    "section_planning_agent": create_planning_agent,
    "section_research_synthesis_agent": create_section_writing_agent,
    "critique_agent": create_critique_agent,
    "report_writing_agent": create_report_writing_agent,
}

# ---- Build graph ----
graph_obj = graph(llm=llm, agent_catalogue=agent_catalogue)
graph = graph_obj.get_graph()


# ---- Core async function ----
async def _run_question(question: str) -> str:
    """
    Run the deep-research graph for a single user question
    and return the final markdown report.
    """
    result = await graph.ainvoke({"topic": question})
    return result["final_report"]


# ---- Public sync API ----
def answer_question(question: str) -> str:
    """
    Synchronous helper: takes a user question and returns
    the markdown answer string.
    """
    return asyncio.run(_run_question(question))


# # ---- CLI entrypoint (optional) ----
# if __name__ == "__main__":
#     user_q = input("Enter your question: ")
#     md_answer = answer_question(user_q)
#     print(md_answer)

from openrouter.errors.responsevalidationerror import ResponseValidationError

if __name__ == "__main__":
    user_q = input("Enter your question: ")
    try:
        md_answer = answer_question(user_q)
        print(md_answer)
    except ResponseValidationError as e:
        print("OpenRouter error response raw body:")
        if hasattr(e, "response") and hasattr(e.response, "text"):
            print(e.response.text)      # 👈 this will show {"error": { "message": "...", "code": 400}}
        else:
            print(repr(e))