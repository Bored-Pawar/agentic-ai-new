# nodes/file_loader.py
from state.agent_state import AgentState
import fitz  # PyMuPDF

def file_loader(state: AgentState) -> AgentState:
    """
    Loads a PDF file, extracts both:
      1. Full raw text (continuous string)
      2. Split lines (list of strings)
    and stores them in state.
    """
    input_file = state["input_file"]

    # Open PDF and read all pages
    doc = fitz.open(input_file)
    all_text = []
    for page in doc:
        page_text = page.get_text("text")
        all_text.append(page_text)
    doc.close()

    # Join all pages into one continuous string
    raw_text = "\n".join(all_text)

    # Create a line-by-line version for old pipeline compatibility
    extracted_lines = [line.strip() for line in raw_text.split("\n") if line.strip()]

    print(f"[file_loader] Extracted {len(extracted_lines)} lines from PDF.")

    return {
        **state,
        "raw_text": raw_text,         # New full-text field
        "extracted": extracted_lines  # Old line-by-line field
    }
