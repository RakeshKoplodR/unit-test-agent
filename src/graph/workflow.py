from langgraph.graph import StateGraph, START, END
from src.graph.agent_state import AgentState
from src.graph.validation_router import ValidationRouter


def build_workflow(
    generate_node,
    validate_node,
    repair_node,
    git_commit_node
):
    graph = StateGraph(AgentState)

    graph.add_node("generate", generate_node)
    graph.add_node("validate", validate_node)
    graph.add_node("repair", repair_node)
    graph.add_node("git_commit", git_commit_node)

    graph.add_edge(START, "generate")
    graph.add_edge("generate", "validate")
    # graph.add_conditional_edges(
    #     "validate",
    #     ValidationRouter.validation_router ,{
    #         "repair": "repair",
    #         "end": END
    #     }
    # )

    graph.add_conditional_edges(
        "validate",
        ValidationRouter.validation_router,{
            "repair": "repair",
            "git_commit": "git_commit",
            "end": END
        }
    )

    graph.add_edge("repair", "validate")
    # Git -> END
    graph.add_edge("git_commit", END)

    return graph.compile()