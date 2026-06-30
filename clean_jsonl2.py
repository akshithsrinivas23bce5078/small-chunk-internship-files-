import os
import json
import re
import PyPDF2

def normalize_text(text):
    return re.sub(r'\W+', '', text).lower()

def extract_pdf_text(pdf_path):
    text = ""
    try:
        with open(pdf_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        pass
    return text

def clean_jsonl():
    base_dir = r"c:\Users\Akshith Srinivas\small-chunk-pdf"
    outputs_dir = os.path.join(base_dir, "outputs")
    pdf_dir = os.path.join(base_dir, "pdf-content")
    
    jsonl_files = [f for f in os.listdir(outputs_dir) if f.endswith('.jsonl')]
    
    for j_file in jsonl_files:
        jsonl_path = os.path.join(outputs_dir, j_file)
        base_name = j_file.replace('.jsonl', '')
        pdf_path = os.path.join(pdf_dir, f"{base_name}.pdf")
        
        pdf_text = extract_pdf_text(pdf_path) if os.path.exists(pdf_path) else ""
        norm_pdf_text = normalize_text(pdf_text) if pdf_text else ""
        
        kept_lines = []
        restored_headings = 0
        
        with open(jsonl_path, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    data = json.loads(line)
                    text = data.get("text", "")
                    heading = data.get("heading", "")
                    
                    if not text.strip():
                        if heading.strip():
                            text = heading.strip()
                            data["text"] = text
                            line = json.dumps(data, ensure_ascii=False) + '\n'
                            restored_headings += 1
                        else:
                            continue
                            
                    is_match = False
                    if norm_pdf_text:
                        norm_chunk = normalize_text(text)
                        if norm_chunk in norm_pdf_text:
                            is_match = True
                        elif len(norm_chunk) > 100 and norm_chunk[:100] in norm_pdf_text:
                            is_match = True
                        elif len(norm_chunk) <= 100 and len(norm_chunk) > 20 and norm_chunk[:20] in norm_pdf_text:
                            is_match = True
                        else:
                            # Lenient fallback: check if first 10 words are in the PDF text
                            words = re.findall(r'\w+', text.lower())
                            if len(words) > 5:
                                first_5_words = "".join(words[:5])
                                if first_5_words in norm_pdf_text:
                                    is_match = True
                            
                    if is_match:
                        kept_lines.append(line)
                        
                except Exception:
                    pass
                    
        with open(jsonl_path, 'w', encoding='utf-8') as f:
            f.writelines(kept_lines)

if __name__ == "__main__":
    clean_jsonl()
