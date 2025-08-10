from state.agent_state import AgentState
import re

# Patterns for identifying header/footer blocks
HEADER_BLOCK = [
    "K. J. Somaiya School of Engineering, Mumbai-77",
    "(Somaiya Vidyavihar University)",
    "Department of Science and Humanities"
]

def text_cleaner(state: AgentState) -> AgentState:
    """
    Cleans extracted text:
    - Removes repeated 3-line header block from each page
    - Removes any other extra repeated lines
    - Keeps only text starting from 'Title'
    - Produces a single clean_text string for LLM
    """
    lines = state.get("extracted", [])
    if not lines:
        return {**state, "clean_text": ""}

    cleaned_lines = []
    i = 0
    while i < len(lines):
        # Detect the 3-line header block
        if (
            i + 2 < len(lines)
            and lines[i].strip() == HEADER_BLOCK[0]
            and lines[i + 1].strip() == HEADER_BLOCK[1]
            and lines[i + 2].strip() == HEADER_BLOCK[2]
        ):
            i += 3  # Skip the whole header block
            continue

        # Skip empty lines
        if not lines[i].strip():
            i += 1
            continue

        cleaned_lines.append(lines[i].strip())
        i += 1

    # Find starting point at "Title"
    start_index = 0
    for idx, line in enumerate(cleaned_lines):
        if re.search(r"^Title", line, re.IGNORECASE):
            start_index = idx
            break

    relevant_text = cleaned_lines[start_index:]

    # Join into one block
    clean_text = "\n".join(relevant_text)

    print(f"[text_cleaner] Cleaned text length: {len(clean_text)} characters")
    return {**state, "clean_text": clean_text}
