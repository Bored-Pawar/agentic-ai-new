# nodes/solver.py
from state.agent_state import AgentState
from typing import List
from langchain_ollama import ChatOllama
import re

# LLMs
llm_code = ChatOllama(model="codellama", temperature=0)
llm_theory = ChatOllama(model="llama3", temperature=0)

def is_code_question(q: str) -> bool:
    """
    Enhanced heuristic to decide if the question needs C code.
    """
    keywords = [
        "write a program", "write program", "code", "implement", "function",
        "c program", "develop", "algorithm", "syntax", "create a program",
        "design a program", "programming", "write a c", "write c code"
    ]
    q_lower = q.lower()
    return any(k in q_lower for k in keywords)

def solver(state: AgentState) -> AgentState:
    """
    Enhanced solver with position-based question classification.
    """
    questions: List[str] = state.get("questions", [])
    content: List[str] = state.get("content", [])

    if not questions:
        print("[solver] No questions found to solve")
        return {**state, "answers": []}

    context_text = "\n".join(content) if content else "No additional context provided."
    answers = []

    print(f"[solver] Processing {len(questions)} questions...")

    # Get question positions to determine type
    question_positions = state.get("question_positions", [])

    for idx, q in enumerate(questions, 1):
        print(f"[solver] Processing question {idx}/{len(questions)}")
        
        try:
            # Determine if this is a coding or theory question based on position
            is_coding = is_coding_question_by_position(idx - 1, question_positions)
            
            if is_coding:
                prompt = create_code_prompt(q, context_text)
                resp = llm_code.invoke(prompt)
                print(f"[solver] Q{idx}: Using CodeLlama (pre-postlab coding question)")
            else:
                prompt = create_theory_prompt(q, context_text)
                resp = llm_theory.invoke(prompt)
                print(f"[solver] Q{idx}: Using Llama3 (post-postlab theory question)")

            # Extract and validate answer
            answer = extract_answer(resp)
            
            # Validate answer quality
            if len(answer.strip()) < 10:
                answer = f"Error: Generated answer too short. Original response: {answer}"
                print(f"[solver] Warning: Short answer for Q{idx}")
            
            answers.append(answer)
            
        except Exception as e:
            error_msg = f"Error processing question: {str(e)}"
            answers.append(error_msg)
            print(f"[solver] Error on Q{idx}: {error_msg}")

    print(f"[solver] Successfully generated {len(answers)} answers")
    
    # Ensure answers list matches questions list length
    while len(answers) < len(questions):
        answers.append("Error: Answer not generated")
    
    return {**state, "answers": answers}

def is_coding_question_by_position(question_index: int, question_positions: list) -> bool:
    """
    Determine if question is coding based on its position relative to 'Post Lab' section.
    Questions before 'Post Lab' = coding
    Questions after 'Post Lab' = theory
    """
    if not question_positions or question_index >= len(question_positions):
        # Fallback to keyword detection if position info not available
        return True  # Default to coding
    
    return question_positions[question_index] == "before_postlab"

def create_code_prompt(question: str, context: str) -> str:
    """Create an optimized prompt for coding questions"""
    return f"""You are a C programming expert. Provide ONLY the C code with sample input/output.

Question: {question}

Context: {context}

Instructions:
- Write complete, working C code only
- Include necessary #include statements
- Add brief inline comments
- Use proper indentation
- After the code, show sample input/output in this format:
  Input: [sample input]
  Output: [expected output]
- Do NOT provide explanations or descriptions
- Do NOT wrap code in markdown blocks or backticks

Provide the C code followed by sample input/output:"""

def create_theory_prompt(question: str, context: str) -> str:
    """Create an optimized prompt for theory questions"""
    return f"""Answer this question concisely in 2-3 sentences maximum. No code examples.

Question: {question}

Context: {context}

Instructions:
- Keep answer brief and to the point
- Do NOT include any code
- Maximum 2-3 sentences
- Focus on key concepts only

Answer:"""

def extract_answer(response) -> str:
    """Extract and clean the answer from LLM response"""
    if hasattr(response, "content"):
        answer = response.content.strip()
    else:
        answer = str(response).strip()
    
    # Clean up common LLM artifacts
    answer = re.sub(r'^(Answer:|Solution:)\s*', '', answer, flags=re.IGNORECASE)
    
    return answer if answer else "No answer generated"