# nodes/router.py
from state.agent_state import AgentState

def router(state: AgentState) -> AgentState:
    """
    Simply forwards the questions and content coming from classifier.
    No need to re-filter — classifier has already done it.
    """
    questions = state.get("questions", [])
    content = state.get("content", [])

    print(f"[router] {len(questions)} questions, {len(content)} content sections found")

    return {
        **state,
        "questions": questions,
        "content": content
    }


def route_decision(state: AgentState) -> str:
    """
    Decide next step:
    - If we have questions, go to solver
    - Otherwise, directly go to collector
    """
    return "solver" if state.get("questions") else "collector"
