from langgraph.graph import StateGraph, END
from src.graph.state import AgentState
from src.graph.nodes.generate_node import GenerateNode
from src.graph.nodes.validate_node import ValidateNode
from src.graph.nodes.repair_node import RepairNode
from src.graph.routers.validation_router import ValidationRouter

class GraphBuilder:

    def build_graph(self):
        graph = StateGraph(AgentState)

        # Add nodes
        graph.add_node("generate", GenerateNode().execute)
        graph.add_node("validate", ValidateNode().execute)
        graph.add_node("repair", RepairNode().execute)

        # Set entry point
        graph.set_entry_point("generate")

        # Add edges
        graph.add_edge("generate","validate")

        # Conditional routing
        graph.add_conditional_edges(
            "validate",
            ValidationRouter().validation_router,
            {
                "repair":"repair",
                "end": END
            }
        )

        graph.add_edge(
            "repair",
            "validate"
        )

        return graph.compile()
