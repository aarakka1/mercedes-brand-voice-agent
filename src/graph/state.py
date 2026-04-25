import operator
from typing import Annotated, TypedDict


class AgentState(TypedDict):
    brief: str
    research_docs: Annotated[list[str], operator.add]
    brand_rules: str
    generated_copy: str
    status: str
