from graph.workflow import app

if __name__ == "__main__":
    initial_state = {
        "input_file": r"C:\Users\Aditya Pramod Pawar\Desktop\PIC_Exp5.pdf",
        "raw_text": "",         # new: entire file text as single string
        "extracted": [],        # list of lines (still kept for meta_extractor)
        "meta": {},
        "clean_text": "",       # new: cleaned experiment text block
        "questions": [],
        "content": [],
        "answers": []
    }
    app.invoke(initial_state)
