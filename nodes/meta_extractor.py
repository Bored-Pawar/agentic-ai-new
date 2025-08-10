import re
from state.agent_state import AgentState
from typing import Dict
from langchain_ollama import ChatOllama  # or whichever LLM wrapper you're using

# ---- LLM Setup ----
# For local models like LLaMA2 via Ollama
llm = ChatOllama(model="mistral", temperature=0)

def meta_extractor(state: AgentState) -> AgentState:
    text_lines = state["extracted"]

    # 1. Narrow down to first 15 lines
    header_section = text_lines[:15]

    # 2. Regex pre-fill (if possible)
    date_pattern = re.compile(r"\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b")
    roll_pattern = re.compile(r"\b\d{1,3}\b")

    date_match = next((m.group() for line in header_section for m in [date_pattern.search(line)] if m), None)
    roll_match = next((m.group() for line in header_section for m in [roll_pattern.search(line)] if m), None)

    # 3. LLM extraction
    llm_input = "\n".join(header_section)
    prompt = f"""
    Extract the following fields from the text below, even if the order or labels vary:
    - Name
    - Date
    - Roll No
    - Div / Batch No

    If a field is not found, return null for it.
    Text:
    {llm_input}
    """

    llm_response = llm.invoke(prompt)
    llm_data = llm_response.content if hasattr(llm_response, "content") else str(llm_response)

    # 4. Combine regex + LLM guesses
    meta: Dict[str, str] = {
        "Name": None,
        "Date": date_match,
        "Roll No": roll_match,
        "Div": None
    }

    # Try to parse from LLM output (simple heuristic)
    for line in llm_data.split("\n"):
        if ":" in line:
            key, val = line.split(":", 1)
            key = key.strip().lower()
            val = val.strip()
            if "name" in key:
                meta["Name"] = val
            elif "date" in key and not meta["Date"]:
                meta["Date"] = val
            elif "roll" in key and not meta["Roll No"]:
                meta["Roll No"] = val
            elif "div" in key or "batch" in key:
                meta["Div"] = val

    print(f"[meta_extractor] Extracted Meta: {meta}")
    return {**state, "meta": meta}
