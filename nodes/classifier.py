from state.agent_state import AgentState
import re

def classifier(state: AgentState) -> AgentState:
    clean_text = state.get("clean_text", "").strip()
    if not clean_text:
        print("[classifier] No clean_text found in state.")
        return state

    questions = []
    content = []
    question_positions = []  # Track if question is before or after postlab
    
    # Split text into lines for processing
    lines = clean_text.split('\n')
    
    # Find questions between "Problem Statement" and "Code"/"Algorithm"
    problem_questions = extract_problem_questions(lines)
    questions.extend(problem_questions)
    question_positions.extend(["before_postlab"] * len(problem_questions))
    
    # Find questions after "Post Lab Subjective/Objective type Questions:" and before "Conclusion:"
    postlab_questions = extract_postlab_questions(lines)
    questions.extend(postlab_questions)
    question_positions.extend(["after_postlab"] * len(postlab_questions))
    
    # Extract content (everything that's not questions)
    content = extract_content(lines)
    
    print(f"[classifier] Found {len(questions)} questions:")
    for i, q in enumerate(questions, 1):
        q_type = "CODING" if question_positions[i-1] == "before_postlab" else "THEORY"
        print(f"  Q{i} ({q_type}): {q[:100]}{'...' if len(q) > 100 else ''}")
    
    return {**state, "questions": questions, "content": content, "question_positions": question_positions}

def extract_problem_questions(lines):
    """Extract questions between Problem Statement and Code/Algorithm sections"""
    questions = []
    in_problem_section = False
    problem_text = []
    
    for line in lines:
        line = line.strip()
        
        # Start collecting after "Problem Statement"
        if re.search(r"problem\s+statement", line, re.IGNORECASE):
            in_problem_section = True
            continue
            
        # Stop collecting when we hit code/algorithm section
        if in_problem_section and (
            re.search(r"^(code|algorithm|implementation|solution)", line, re.IGNORECASE) or
            line.startswith("```") or
            line.startswith("#include")
        ):
            break
            
        if in_problem_section and line:
            problem_text.append(line)
    
    # Join all problem text and split into individual questions
    if problem_text:
        full_text = " ".join(problem_text)
        questions.extend(split_into_questions(full_text))
    
    return questions

def extract_postlab_questions(lines):
    """Extract questions between 'Post Lab' section and 'Conclusion'"""
    questions = []
    in_postlab_section = False
    postlab_text = []
    
    for line in lines:
        line = line.strip()
        
        # Start collecting after "Post Lab Subjective/Objective type Questions:"
        if re.search(r"post\s+lab.*questions", line, re.IGNORECASE):
            in_postlab_section = True
            continue
            
        # Stop collecting when we hit "Conclusion:"
        if in_postlab_section and re.search(r"^conclusion", line, re.IGNORECASE):
            break
            
        if in_postlab_section and line:
            postlab_text.append(line)
    
    # Join all postlab text and split into individual questions
    if postlab_text:
        full_text = " ".join(postlab_text)
        questions.extend(split_into_questions(full_text))
    
    return questions

def split_into_questions(text):
    """Split a block of text into individual questions"""
    questions = []
    
    # Method 1: Split by numbered patterns (1. 2. 3. etc.)
    numbered_parts = re.split(r'\b(\d+\.)\s+', text)
    
    if len(numbered_parts) > 1:
        # We found numbered questions
        for i in range(1, len(numbered_parts), 2):
            if i + 1 < len(numbered_parts):
                question_text = numbered_parts[i + 1].strip()
                if question_text:
                    questions.append(clean_question_text(question_text))
    else:
        # Method 2: Split by bullet points or other patterns
        bullet_parts = re.split(r'\s*[●•]\s+', text)
        if len(bullet_parts) > 1:
            for part in bullet_parts[1:]:  # Skip first empty part
                part = part.strip()
                if part:
                    questions.append(clean_question_text(part))
        else:
            # Method 3: Split by sentence endings followed by "Write"
            sentence_split = re.split(r'(?<=\.)\s+(?=Write)', text)
            for part in sentence_split:
                part = part.strip()
                if part and len(part) > 20:  # Filter out very short fragments
                    questions.append(clean_question_text(part))
    
    return questions

def clean_question_text(text):
    """Clean and format individual question text"""
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Remove trailing periods if followed by nothing
    text = re.sub(r'\.$', '', text)
    
    # Ensure question ends properly
    if not text.endswith(('.', '?', ':', ')')):
        text += '.'
    
    return text

def extract_content(lines):
    """Extract content sections (theory, explanations, etc.)"""
    content = []
    current_content = []
    
    content_keywords = [
        "theory", "explanation", "concept", "definition", 
        "introduction", "background", "overview"
    ]
    
    for line in lines:
        line = line.strip()
        
        # Check if this line starts a content section
        if any(keyword in line.lower() for keyword in content_keywords):
            if current_content:
                content.append(" ".join(current_content))
                current_content = []
            current_content.append(line)
        elif current_content and line and not re.match(r'^\d+\.', line):
            current_content.append(line)
        elif current_content and (not line or re.match(r'^\d+\.', line)):
            # End of content section
            content.append(" ".join(current_content))
            current_content = []
    
    # Add any remaining content
    if current_content:
        content.append(" ".join(current_content))
    
    return content