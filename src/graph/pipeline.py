from langgraph.graph import END, StateGraph

from src.agents.brand_analyst import brand_analyst_node
from src.agents.copywriter import copywriter_node
from src.agents.researcher import researcher_node
from src.graph.state import AgentState
from src.telemetry.setup import init_telemetry

# Initialise OpenTelemetry once at import time
init_telemetry()


def build_pipeline():
    graph = StateGraph(AgentState)

    graph.add_node("researcher", researcher_node)
    graph.add_node("brand_analyst", brand_analyst_node)
    graph.add_node("copywriter", copywriter_node)

    graph.set_entry_point("researcher")
    graph.add_edge("researcher", "brand_analyst")
    graph.add_edge("brand_analyst", "copywriter")
    graph.add_edge("copywriter", END)

    return graph.compile()


pipeline = build_pipeline()
