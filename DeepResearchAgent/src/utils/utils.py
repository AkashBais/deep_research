from pydantic import BaseModel
from typing import List,Dict,Any,Union
from ..core.schema_aftifacts import SearchQuery
from functools import wraps
from langchain_community.utilities.tavily_search import TavilySearchAPIWrapper
import asyncio
from dataclasses import asdict, dataclass
import tiktoken
from typing import List, Dict, Union, Any
import tiktoken
from .artifacts import AnalysisStatus
from ..core.schema_aftifacts import Section
from typing import Any,Callable
import os

from ..utils.logger import setup_logger
logger = setup_logger()

# just to handle objects created from LLM reponses
@dataclass
class SearchQuery:
    search_query: str
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
   
    
TavilySearch = TavilySearchAPIWrapper()

def singleton(cls):
    
    """Enforces singleton pattern using decorator"""
    
    instance_registry = {}
    
    @wraps(cls)
    def wrapper(*args, **kwargs):
        
        if cls not in instance_registry:
            instance_registry[cls] = cls(*args, **kwargs)
            
        return instance_registry[cls]
    
    return wrapper


def async_retry(exception: Exception ,retry_count: int = 2, delay = 0.5):
    
    def decorator(func):
        
        @wraps(func)
        async def wrapper_function(*args, **kwargs):
            last_exc = None
            for attempts in range(retry_count + 1):
                try:
                    research_plan_result = await func(*args, **kwargs)
                    return research_plan_result
                
                except Exception as e:
                    last_exc = e
                    if attempts < retry_count:
                        await asyncio.sleep(delay)

            if last_exc:
                return {"sections": None,'status' : {f"task_formulation" :AnalysisStatus.FAILED} }
            
            
        
        return wrapper_function
    return decorator

async def search_web(
                    search_queries: List[Union[str,SearchQuery]],
                    include_raw_content: bool=False,
                    max_results: int = 5,
                    include_answer:bool = False,
                    search_depth: str = "advanced"
                            ):
    
    search_tasks = []
    
    for query in search_queries:
        query_str = query.search_query if isinstance(query, SearchQuery) else str(query)
        
        try:
            search_tasks.append(
                TavilySearch.raw_results_async(
                                query = query_str,
                                max_results=max_results,
                                include_answer=include_answer,
                                include_raw_content = include_raw_content,
                                search_depth = search_depth,
                                )
                                )
        except Exception as e:
            print(f"Error creating search task for query '{query_str}': {e}")
            continue
        
    try:
        if not search_tasks:
            return []
        search_result = await asyncio.gather(*search_tasks,return_exceptions=True)
    
        valid_results = [doc for doc in search_result if not isinstance(doc,Exception)]
        
        return valid_results
    except Exception as e:
        print(f"Error during search queries: {e}")
        return []


def flatten_list(nested_list: Any) -> list:
    """Flatten any number of nested lists into a single list."""
    flat_list = []
    if isinstance(nested_list, list):
        for item in nested_list:
            flat_list.extend(flatten_list(item))
    else:
        flat_list.append(nested_list)
    return flat_list

def format_search_results(
                        search_results: Union[List[Any],Dict[str,Any]],
                        include_raw_content: bool = False,
                        max_words: int = 5000,
                        model:str = "gpt-4o"
                        ):
    
    # encoding = tiktoken.encoding_for_model(model)
    sources = []
    
    if isinstance(search_results,dict):
        if 'results' in search_results:
            sources.extend(search_results['results'])
        else:
            sources.append(search_results)
    elif isinstance(search_results,list):
        search_results = flatten_list(search_results)
        for result in search_results:
            if isinstance(result,dict):
                if 'results' in result:
                    sources.extend(result['results'])
                else:
                    sources.append(result)
            elif isinstance(result,list):
                sources.extend(result)
                
    if not sources:
        return "No search results found."
    
    unique_sources = {}
    
    for source in sources:
        
        if isinstance(source,dict) and 'url' in source:
            if source['url'] not in unique_sources:
                unique_sources[source['url']] = source
       
    # return unique_sources
    formated_text = "The search query results: \n\n"
    
    for idx,(_, value) in enumerate(unique_sources.items()):
        formated_text+= f"Source Index:{idx}\n\n"
        formated_text+= f"Source Title:{value.get('title','UnTitled')}\n\n"
        formated_text+= f"Source URL:{value.get('url','URL un-available')}\n\n"
        formated_text+= f"Query relevant source content:{value.get('content','content un-available')}\n\n"
        
        if include_raw_content:
            raw_content = value.get('raw_content','')
            if raw_content:
                # encoded_content = encoding.encode(raw_content)
                # encoded_content = encoded_content[:max_tokens]
                # encoded_content = encoding.decode(raw_content)
                # formated_text+= f"RAW truncted source content:{formated_text}\n\n"
                
                # Split raw_content into words
                words = raw_content.split()
                # Truncate to maximum word count
                truncated_words = words[:max_words]

                # Join words back into a string
                truncated_content = " ".join(truncated_words)

                # Append the truncated content to formatted_text
                formated_text += f"RAW truncted source content: {truncated_content}\n\n"
        
    return formated_text.strip()
    
def format_sections(sections: list[Section]) -> str:
    """ Format a list of report sections into a single text string """
    formatted_str = ""
    for idx, section in enumerate(sections, 1):
        
        logger.info(f"Formating section {section.name} with content: {section.content[:500]}")
        formatted_str += f"""
        {'='*60}
        Section {idx}: {section.name}
        {'='*60}
        Description:
        {section.description}
        Content:
        {section.content if section.content else '[Not yet written]'}

        """
    return formatted_str 


# def create_generic_async_handler(func: Callable[..., Any], *args, **kwargs) -> Callable[[Any], Any]:
#     # This outer function creates a closure that "remembers" func and its args except state
#     async def handler(state):
#         # This is the actual async function that will be used by the node
#         return await func(state=state, *args, **kwargs)
#     return handler       

import asyncio
from groq import RateLimitError  # groq's client exception for 429s[web:60]

def create_generic_async_handler(
    func: Callable[..., Any],
    *args,
    retry_delay: float = float(os.environ["retry_delay"]),   # seconds to wait on 429
    **kwargs,
) -> Callable[[Any], Any]:
    async def handler(state):
        try:
            return await func(state=state, *args, **kwargs)
        except RateLimitError:
            # simple backoff + single retry
            await asyncio.sleep(retry_delay)
            return await func(state=state, *args, **kwargs)

    return handler







    

    