from typing import List, Dict, TypedDict

class AgentState(TypedDict):
    input_file: str
    raw_text: str
    extracted: list[str]
    clean_text: str
    classified: list[dict]
    questions: list[str]
    question_positions: list[str]  
    content: list[str]
    answers: list[str]
    meta: dict