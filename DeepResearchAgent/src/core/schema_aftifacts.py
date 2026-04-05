# from pydantic import BaseModel,Field,validator
# from typing import List,Dict

# class DefaultOutputSchema(BaseModel):
#     """
#     Structured output schema for deep research agents requiring comprehensive critical thinking.
#     """

#     thought: str = Field(
#         ...,
#         description=(
#             "A thorough reasoning process demonstrating the agent's analytical rigor. Structure as:\n"
#             "1. **Hypothesis Formation**: Explicit statement of working assumptions\n"
#             "2. **Evidence Evaluation**: Critical analysis of source credibility and contradictions\n"
#             "3. **Confidence Scoring**: Numerical (0-1) and qualitative uncertainty assessment\n"
#             "4. **Assumption Declaration**: Clear identification of foundational premises\n"
#             "5. **Implications Mapping**: Connections to broader research context\n\n"
            
#             "Requirements:\n"
#             "- Trace all claims to specific sources\n"
#             "- Address contradictory evidence explicitly\n"
#             "- Quantify uncertainty using Bayesian reasoning\n"
#             "- Maintain logical thread from hypothesis to conclusion\n"
#             "- Minimum 5 coherent, interlinked sentences"
#         ),
#         example=(
#             "Hypothesis: X phenomenon is primarily driven by Y mechanism (Smith et al. 2023). "
#             "Supporting evidence from 3 RCTs shows correlation strength R=0.82 (95% CI 0.79-0.85), "
#             "though conflicting data exists from longitudinal study Z (Johnson 2022). "
#             "Confidence: 0.78 (Moderate-High) due to sample size limitations in key studies. "
#             "Assumes constant environmental factors based on meta-analysis A (Chen 2024). "
#             "If valid, this suggests revision of theoretical framework B across domains."
#         )
#     )
    
#     detailed_analysis: str = Field(
#         ...,
#         description=(
#             "Comprehensive documentation of research methodology and findings structured as:\n"
#             "## Methodology\n"
#             "- Search strategy with inclusion/exclusion criteria\n"
#             "- Quality assessment rubric for sources\n"
#             "- Analytical techniques with justification\n\n"
            
#             "## Evidence Synthesis\n"
#             "- Weighted analysis of supporting/contradictory evidence\n"
#             "- Temporal evolution of findings\n"
#             "- Sensitivity analysis of key assumptions\n\n"
            
#             "## Limitations\n"
#             "- Scope boundaries with rationale\n"
#             "- Potential confounding factors\n"
#             "- Known gaps in current literature\n\n"
            
#             "## Implications\n"
#             "- Theoretical consequences\n"
#             "- Practical applications\n"
#             "- Future research directions\n\n"
            
#             "Format: Academic paper structure with APA citations"
#         ),
#         min_length=1500
#     )

# # defines structure for queries generated for deep research
# class SearchQuery(BaseModel):
#     search_query: str = Field(None, description="Query for web search. Genrate 1 queries at MAX per step")


# class Queries(BaseModel):
    
#     intent_summary: str = Field(
#         ...,
#         description=(
#             """Concise analysis of both explicit and implicit research goals.
#             Should identify primary objectives and underlying assumptions."""
#         )
#     )
    
#     search_strategy: str = Field(
#         ...,
#         description=(
#         """Rationale for query selection approach. 
#             Should explain: 
#                 1. How it enables better results for user task
#                 2. Explicit requirement coverage
#                 3. Implicit need addressing mechanisms
#                 4. **Offer a range of perspectives to ensure the user gains a comprehensive understanding of the query.**
#         """
#         ),
#     )
    
#     queries: List[SearchQuery] = Field(
#         ...,
#         description=(
#             "List of targeted search queries to gather a better understanding of the users task"
#         ),
#     )
    
# # defines structure for each section in the report
# # class Section(BaseModel):
# #     name: str = Field(
# #         description="Name for a particular section of the report.",
# #     )
# #     description: str = Field(
# #         description="Brief overview of the main topics and concepts to be covered in this section.",
# #     )
# #     research: bool = Field(
# #         description="Whether to perform web search for this section of the report.This must be True for all sections except generic sections like Introduction, Consclusion etc to get latest information on any topic"
# #     )
# #     success_criteria: str = Field(
# #         description="What type of information this section should contain and list the key questions it must answer as part of research objectives."
# #     )
# #     content: str = Field(
# #         description="This is the actual text for the section.Detailed content of this section."
# #     )

# class Section(BaseModel):
#     name: str = Field(
#         description="Name for a particular section of the report."
#         )
#     description: str = Field(
#         description="Brief overview of the main topics and concepts to be covered in this section."
#         )
#     research: bool = Field(
#         description="Whether to perform web search for this section..."
#         )
#     success_criteria: str = Field(
#         description="What type of information this section should contain..."
#         )
#     content: str = Field(
#         description="REQUIRED: This is the actual detailed text content for the section. Must be comprehensive and substantial (minimum 200 words). This field cannot be empty.",
#         min_length=50  
#     )

# class Genration(BaseModel):
#     genration: str = Field("Responce genrated by the LLM")

# class PlanSteps(BaseModel):
#     individual_step: str = Field(
#         description="A particular step in the overall section research plan.",
#     )
#     step_search_queries: List[SearchQuery] = Field(
#         description="A list of web search queries for the step in the overall section research plan.Strictly Genrate 1 query per step and NO more"
#     )
       
# # defines structure for each section in the report
# class SectionPlan(BaseModel):
#     name: str = Field(
#         description="Name for a particular section of the report.",
#     )
#     success_criteria: str = Field(
#         description="What type of information this section should contain and list the key questions it must answer as part of research objectives."
#     )
#     section_research_plan: list[PlanSteps] = Field(
#         description="The research plan for this section."
#     )

    
# class Sections(BaseModel):
#     sections: List[Section] = Field(
#         description="All the Sections of the overall report.",
#     )
    

    
# # defines structure for each critique in the report
# class Critique(BaseModel):
#     name: str = Field(
#         description="Name for a particular section of the critique.",
#     )
#     thought: str = Field(
#         description="Brief through process before genrating the critique",
#     )
#     success_criteria: str = Field(
#         description="Success criteria basis on which the critique was formed."
#     )
#     needs_revision:bool = Field(
#         description="Boolean field set to TRUE only when the section needs revision and FALSE when no rivison is needed"
#     )
#     content: str = Field(
#         description="The content for the critique if the needs_revision is TRUE or set to 'No rivisions needed'"
#     )
    


from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field
from pydantic import field_validator

class LlmSafeBaseModel(BaseModel):
    """
    Base model that behaves leniently for LLM outputs:
    - All subclasses can accept extra fields without errors.
    - Missing fields just use their default values instead of raising.
    """

    class Config:
        extra = "allow"  # ignore / store extra fields instead of raising


# ---------------------------------------------------------------------------
# Default final output
# ---------------------------------------------------------------------------


class DefaultOutputSchema(LlmSafeBaseModel):
    """
    Structured output schema for deep research agents requiring comprehensive critical thinking.
    All fields are optional so missing keys from the LLM do not raise validation errors.
    """

    thought: Optional[str] = Field(
        default=None,
        description=(
            "A thorough reasoning process demonstrating the agent's analytical rigor. Structure as:\n"
            "1. **Hypothesis Formation**: Explicit statement of working assumptions\n"
            "2. **Evidence Evaluation**: Critical analysis of source credibility and contradictions\n"
            "3. **Confidence Scoring**: Numerical (0-1) and qualitative uncertainty assessment\n"
            "4. **Assumption Declaration**: Clear identification of foundational premises\n"
            "5. **Implications Mapping**: Connections to broader research context\n\n"
            "Requirements:\n"
            "- Trace all claims to specific sources\n"
            "- Address contradictory evidence explicitly\n"
            "- Quantify uncertainty using Bayesian reasoning\n"
            "- Maintain logical thread from hypothesis to conclusion\n"
            "- Minimum 5 coherent, interlinked sentences"
        ),
        example=(
            "Hypothesis: X phenomenon is primarily driven by Y mechanism (Smith et al. 2023). "
            "Supporting evidence from 3 RCTs shows correlation strength R=0.82 (95% CI 0.79-0.85), "
            "though conflicting data exists from longitudinal study Z (Johnson 2022). "
            "Confidence: 0.78 (Moderate-High) due to sample size limitations in key studies. "
            "Assumes constant environmental factors based on meta-analysis A (Chen 2024). "
            "If valid, this suggests revision of theoretical framework B across domains."
        ),
    )

    detailed_analysis: Optional[str] = Field(
        default=None,
        description=(
            "Comprehensive documentation of research methodology and findings structured as:\n"
            "## Methodology\n"
            "- Search strategy with inclusion/exclusion criteria\n"
            "- Quality assessment rubric for sources\n"
            "- Analytical techniques with justification\n\n"
            "## Evidence Synthesis\n"
            "- Weighted analysis of supporting/contradictory evidence\n"
            "- Temporal evolution of findings\n"
            "- Sensitivity analysis of key assumptions\n\n"
            "## Limitations\n"
            "- Scope boundaries with rationale\n"
            "- Potential confounding factors\n"
            "- Known gaps in current literature\n\n"
            "## Implications\n"
            "- Theoretical consequences\n"
            "- Practical applications\n"
            "- Future research directions\n\n"
            "Format: Academic paper structure with APA citations"
        ),
        # keep min_length only if you *want* failures for very short content
        # remove it entirely if you never want length-based validation errors
        # min_length=1500,
    )


# ---------------------------------------------------------------------------
# Search queries
# ---------------------------------------------------------------------------


class SearchQuery(LlmSafeBaseModel):
    search_query: Optional[str] = Field(
        default=None,
        description="Query for web search. Generate 1 query at MAX per step.",
    )


class Queries(LlmSafeBaseModel):
    intent_summary: Optional[str] = Field(
        default=None,
        description=(
            "Concise analysis of both explicit and implicit research goals. "
            "Should identify primary objectives and underlying assumptions."
        ),
    )

    search_strategy: Optional[str] = Field(
        default=None,
        description=(
            "Rationale for query selection approach.\n"
            "Should explain:\n"
            "  1. How it enables better results for user task\n"
            "  2. Explicit requirement coverage\n"
            "  3. Implicit need addressing mechanisms\n"
            "  4. Offer a range of perspectives to ensure the user gains a "
            "comprehensive understanding of the query."
        ),
    )

    queries: Optional[List[SearchQuery]] = Field(
        default=None,
        description=(
            "List of targeted search queries to gather a better understanding of the user's task."
        ),
    )


# ---------------------------------------------------------------------------
# Sections and section content
# ---------------------------------------------------------------------------


class Section(LlmSafeBaseModel):
    name: Optional[str] = Field(
        default=None,
        description="Name for a particular section of the report.",
    )
    description: Optional[str] = Field(
        default=None,
        description="Brief overview of the main topics and concepts to be covered in this section.",
    )
    research: bool = Field(
        default=False,
        description="Whether to perform web search for this section.",
    )
    success_criteria: Optional[str] = Field(
        default=None,
        description="What type of information this section should contain.",
    )
    content: Optional[str] = Field(
        default=None,
        description=(
            "This is the actual detailed text content for the section. "
            "Should be comprehensive and substantial. This field may be empty "
            "if the model failed to generate it; callers should handle that case."
        ),
        # remove min_length constraint to avoid validation failures
        # min_length=50,
    )
    @field_validator("research", mode="before")
    @classmethod
    def coerce_bool(cls, v):
        """Guard against model returning 'true'/'false' strings."""
        if isinstance(v, str):
            return v.lower() == "true"
        return bool(v)


class Genration(LlmSafeBaseModel):
    # keeping your original class name to avoid breaking imports
    genration: Optional[str] = Field(
        default=None,
        description="Response generated by the LLM.",
    )


# ---------------------------------------------------------------------------
# Planning steps
# ---------------------------------------------------------------------------


class PlanSteps(LlmSafeBaseModel):
    individual_step: Optional[str] = Field(
        default=None,
        description="A particular step in the overall section research plan.",
    )
    # step_search_queries: Optional[List[SearchQuery]] = Field(
    #     default=None,
    #     description=(
    #         "A list of web search queries for the step in the overall section research plan. "
    #         "Intended: generate 1 query per step."
    #     ),
    # )

    step_search_queries: List[str] = Field(
        default_factory=list,
        description="Web search query strings for this step. Generate 1 query per step MAX.",
    )


class SectionPlan(LlmSafeBaseModel):
    name: Optional[str] = Field(
        default=None,
        description="Name for a particular section of the report.",
    )
    success_criteria: Optional[str] = Field(
        default=None,
        description=(
            "What type of information this section should contain and the key "
            "questions it must answer as part of research objectives."
        ),
    )
    # section_research_plan: Optional[List[PlanSteps]] = Field(
    #     default=None,
    #     description="The research plan for this section.",
    # )
    section_research_plan: List[PlanSteps] = Field(
        default_factory=list,
        description="The research plan for this section.",
    )


class Sections(LlmSafeBaseModel):
    sections: Optional[List[Section]] = Field(
        default=None,
        description="All the sections of the overall report.",
    )


# ---------------------------------------------------------------------------
# Critique
# ---------------------------------------------------------------------------


class Critique(LlmSafeBaseModel):
    name: Optional[str] = Field(
        default=None,
        description="Name for a particular section of the critique.",
    )
    thought: Optional[str] = Field(
        default=None,
        description="Brief thought process before generating the critique.",
    )
    success_criteria: Optional[str] = Field(
        default=None,
        description="Success criteria on which the critique was formed.",
    )
    needs_revision: Optional[bool] = Field(
        default=None,
        description=(
            "Boolean flag; set to TRUE only when the section needs revision and FALSE when no revision is needed."
        ),
    )
    content: Optional[str] = Field(
        default=None,
        description=(
            "The content for the critique if needs_revision is TRUE or "
            "a short note like 'No revisions needed'."
        ),
    )