from langgraph.graph import StateGraph, END
from state.agent_state import AgentState
from nodes.file_loader import file_loader
from nodes.meta_extractor import meta_extractor
from nodes.text_cleaner import text_cleaner   
from nodes.classifier import classifier
from nodes.router import router, route_decision
from nodes.solver import solver
from nodes.collector import collector

workflow = StateGraph(AgentState)

# Add nodes
workflow.add_node("file_loader", file_loader)        
workflow.add_node("meta_extractor", meta_extractor)  
workflow.add_node("text_cleaner", text_cleaner)     
workflow.add_node("classifier", classifier)         
workflow.add_node("solver", solver)
workflow.add_node("collector", collector)

# Entry point
workflow.set_entry_point("file_loader")

# Edges
workflow.add_edge("file_loader", "meta_extractor")
workflow.add_edge("meta_extractor", "text_cleaner")
workflow.add_edge("text_cleaner", "classifier")
workflow.add_edge("classifier", "router")
workflow.add_conditional_edges("router", route_decision)
workflow.add_edge("solver", "collector")
workflow.add_edge("collector", END)

# Compile graph
app = workflow.compile()
