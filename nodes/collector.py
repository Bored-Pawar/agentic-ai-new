# nodes/collector.py
import json
from state.agent_state import AgentState
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.oxml.shared import OxmlElement, qn
from datetime import datetime
import re

def collector(state: AgentState) -> AgentState:
    """
    Collects final answers, content, and meta information.
    Saves them to both DOCX and JSON formats.
    """
    final_answers = state.get("answers", [])
    final_questions = state.get("questions", [])
    final_content = state.get("content", [])
    meta_info = state.get("meta", {})

    print("[collector] Final Results:")
    print(f"  - {len(final_questions)} questions")
    print(f"  - {len(final_answers)} answers")
    print(f"  - Meta: {meta_info}")

    # Create DOCX document
    create_docx_report(final_questions, final_answers, final_content, meta_info)
    
    # Also save JSON backup
    save_json_backup(final_answers, final_content, meta_info)

    return state

def create_docx_report(questions, answers, content, meta_info):
    """Create a professionally formatted DOCX report"""
    doc = Document()
    
    # Set up styles
    setup_document_styles(doc)
    
    # Add header section
    add_header_section(doc, meta_info)
    
    # Add content overview if available
    if content:
        add_content_section(doc, content)
    
    # Add questions and answers
    add_qa_section(doc, questions, answers)
    
    # Add footer
    add_footer_section(doc)
    
    # Save document
    output_path = Path("Assignment_Solution.docx")
    doc.save(output_path)
    print(f"\n[collector] DOCX report saved to {output_path.resolve()}")

def setup_document_styles(doc):
    """Set up custom styles for the document"""
    # Title style
    try:
        title_style = doc.styles['Title']
    except:
        title_style = doc.styles.add_style('Title', WD_STYLE_TYPE.PARAGRAPH)
    title_style.font.name = 'Arial'
    title_style.font.size = Pt(16)
    title_style.font.bold = True
    
    # Heading styles
    try:
        heading1_style = doc.styles['Heading 1']
        heading1_style.font.name = 'Arial'
        heading1_style.font.size = Pt(14)
        heading1_style.font.bold = True
    except:
        pass
    
    try:
        heading2_style = doc.styles['Heading 2']
        heading2_style.font.name = 'Arial'
        heading2_style.font.size = Pt(12)
        heading2_style.font.bold = True
    except:
        pass

def add_header_section(doc, meta_info):
    """Add document header with student information"""
    # Title
    title = doc.add_heading('Programming Assignment Solution', 0)
    title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    
    # Student info table
    table = doc.add_table(rows=4, cols=2)
    table.style = 'Table Grid'
    
    # Get or prompt for student information
    student_info = get_student_info(meta_info)
    
    # Fill in student information
    info_fields = [
        ('Name:', student_info.get('Name', 'N/A')),
        ('Roll No:', student_info.get('Roll No', 'N/A')),
        ('Division/Batch:', student_info.get('Div', 'N/A')),
        ('Date:', student_info.get('Date', datetime.now().strftime('%d/%m/%Y')))
    ]
    
    for i, (field, value) in enumerate(info_fields):
        table.cell(i, 0).text = field
        table.cell(i, 1).text = str(value)
        # Make field names bold
        table.cell(i, 0).paragraphs[0].runs[0].bold = True
    
    doc.add_paragraph()  # Add space

def get_student_info(meta_info):
    """Get student information with hardcoded defaults"""
    student_info = {}
    
    # Use hardcoded values instead of prompting
    student_info['Name'] = "Aditya Pramod Pawar"
    student_info['Roll No'] = "16010124238"
    student_info['Div'] = "D1"
    student_info['Date'] = datetime.now().strftime('%d/%m/%Y')  # Today's date
    
    print(f"[collector] Using student info: {student_info}")
    return student_info

def add_content_section(doc, content):
    """Add content/theory section if available"""
    if not content:
        return
        
    doc.add_heading('Background/Theory', level=1)
    
    for i, content_item in enumerate(content, 1):
        if content_item.strip():
            p = doc.add_paragraph()
            p.add_run(f"Section {i}: ").bold = True
            p.add_run(content_item)
    
    doc.add_paragraph()  # Add space

def add_qa_section(doc, questions, answers):
    """Add questions and answers section"""
    doc.add_heading('Questions and Solutions', level=1)
    
    # Get question positions from state if available
    question_positions = []  # This would come from state in real implementation
    
    # Handle case where we have different numbers of questions and answers
    max_items = max(len(questions), len(answers))
    
    for i in range(max_items):
        # Add question
        question_text = questions[i] if i < len(questions) else f"Question {i+1} not found"
        doc.add_heading(f'Question {i+1}', level=2)
        
        question_para = doc.add_paragraph()
        question_para.add_run('Q: ').bold = True
        question_para.add_run(question_text)
        
        # Add answer
        answer_text = answers[i] if i < len(answers) else "Answer not generated"
        
        # Determine question type based on position (before postlab = coding, after = theory)
        # For now, use keyword detection as fallback
        is_coding = is_code_question(question_text)
        
        if is_coding:
            # For code questions, format code and add input/output
            answer_para = doc.add_paragraph()
            answer_para.add_run('Answer: ').bold = True
            add_code_with_io_formatted(doc, answer_text)
        else:
            # For theory questions, add text answer
            answer_para = doc.add_paragraph()
            answer_para.add_run('Answer: ').bold = True
            answer_para.add_run(answer_text)
        
        doc.add_paragraph()  # Add space between questions

def add_code_with_io_formatted(doc, answer_text):
    """Add code with input/output formatting"""
    # Split answer into code and input/output parts
    parts = answer_text.split("Input:")
    
    if len(parts) > 1:
        # We have code + input/output
        code_part = parts[0].strip()
        io_part = "Input:" + parts[1]
        
        # Add the code
        clean_code = clean_code_text(code_part)
        if clean_code:
            table = doc.add_table(rows=1, cols=1)
            table.cell(0, 0).text = clean_code
            cell_para = table.cell(0, 0).paragraphs[0]
            cell_para.runs[0].font.name = 'Courier New'
            cell_para.runs[0].font.size = Pt(10)
            table.style = 'Light Shading'
        
        # Add input/output section
        doc.add_paragraph()
        io_para = doc.add_paragraph()
        io_para.add_run('Sample Input/Output:').bold = True
        
        io_table = doc.add_table(rows=1, cols=1)
        io_table.cell(0, 0).text = io_part.strip()
        io_cell_para = io_table.cell(0, 0).paragraphs[0]
        io_cell_para.runs[0].font.name = 'Courier New'
        io_cell_para.runs[0].font.size = Pt(9)
        io_table.style = 'Light List'
        
    else:
        # Just code, no input/output
        add_code_formatted_answer(doc, answer_text)

def is_code_question(question_text):
    """Check if the question is asking for code"""
    keywords = [
        "write a program", "write program", "code", "implement", "function",
        "c program", "develop", "algorithm", "create a program",
        "design a program", "programming", "write a c", "write c code"
    ]
    return any(keyword in question_text.lower() for keyword in keywords)

def add_code_formatted_answer(doc, answer_text):
    """Add code with proper formatting - no duplicates"""
    # Clean the answer text - remove any markdown artifacts
    clean_code = clean_code_text(answer_text)
    
    # Add code in a formatted table
    table = doc.add_table(rows=1, cols=1)
    table.cell(0, 0).text = clean_code
    cell_para = table.cell(0, 0).paragraphs[0]
    cell_para.runs[0].font.name = 'Courier New'
    cell_para.runs[0].font.size = Pt(10)
    table.style = 'Light Shading'

def clean_code_text(text):
    """Clean code text and remove duplicates/markdown"""
    # Remove markdown code blocks
    text = re.sub(r'```[\w]*\n?', '', text)
    text = re.sub(r'```', '', text)
    
    # Remove "Code:" prefix if present
    text = re.sub(r'^Code:\s*', '', text, flags=re.IGNORECASE)
    
    # Remove duplicate code blocks (split by lines and find duplicates)
    lines = text.split('\n')
    
    # Remove completely duplicate consecutive sections
    cleaned_lines = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line:
            # Check if this line starts a duplicate block
            if line.startswith('#include') or line.startswith('int main'):
                # Look for duplicate block
                block_end = find_block_end(lines, i)
                if block_end > i:
                    block = lines[i:block_end+1]
                    # Check if the same block appears later
                    next_occurrence = find_duplicate_block(lines, block, block_end+1)
                    if next_occurrence == -1:
                        # No duplicate, add this block
                        cleaned_lines.extend(block)
                    # Skip to end of current block
                    i = block_end + 1
                else:
                    cleaned_lines.append(line)
                    i += 1
            else:
                cleaned_lines.append(line)
                i += 1
        else:
            i += 1
    
    return '\n'.join(cleaned_lines).strip()

def find_block_end(lines, start):
    """Find the end of a code block starting from 'start' index"""
    brace_count = 0
    for i in range(start, len(lines)):
        line = lines[i].strip()
        if '{' in line:
            brace_count += line.count('{')
        if '}' in line:
            brace_count -= line.count('}')
            if brace_count == 0 and '}' in line:
                return i
    return len(lines) - 1

def find_duplicate_block(lines, block, start_search):
    """Find if the same block appears later in the lines"""
    block_str = ' '.join(line.strip() for line in block)
    for i in range(start_search, len(lines)):
        if i + len(block) <= len(lines):
            candidate_block = lines[i:i+len(block)]
            candidate_str = ' '.join(line.strip() for line in candidate_block)
            if block_str == candidate_str:
                return i
    return -1

def add_footer_section(doc):
    """Add footer with generation timestamp"""
    doc.add_paragraph()
    footer_para = doc.add_paragraph()
    footer_para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    footer_run = footer_para.add_run(f'Generated on {datetime.now().strftime("%B %d, %Y at %I:%M %p")}')
    footer_run.font.size = Pt(9)
    footer_run.font.italic = True

def save_json_backup(answers, content, meta_info):
    """Save JSON backup for data processing"""
    results = {
        "meta": meta_info,
        "answers": answers,
        "content": content,
        "generated_at": datetime.now().isoformat()
    }

    output_path = Path("results_backup.json")
    with output_path.open("w", encoding="utf-8") as f:
        json.dump(results, f, indent=4, ensure_ascii=False)

    print(f"[collector] JSON backup saved to {output_path.resolve()}")