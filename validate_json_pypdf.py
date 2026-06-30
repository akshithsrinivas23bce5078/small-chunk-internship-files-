import os
import json
import re
import PyPDF2

def normalize_text(text):
    # Remove all non-alphanumeric characters and convert to lowercase for robust matching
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
        print(f"Error reading PDF {pdf_path}: {e}")
    return text

def main():
    base_dir = r"c:\Users\Akshith Srinivas\small-chunk-pdf"
    outputs_dir = os.path.join(base_dir, "outputs")
    pdf_dir = os.path.join(base_dir, "pdf-content")
    
    jsonl_files = [f for f in os.listdir(outputs_dir) if f.endswith('.jsonl')]
    
    report = []
    
    for j_file in jsonl_files:
        jsonl_path = os.path.join(outputs_dir, j_file)
        base_name = j_file.replace('.jsonl', '')
        pdf_path = os.path.join(pdf_dir, f"{base_name}.pdf")
        
        report.append(f"--- Validating {j_file} ---")
        
        pdf_text = ""
        if os.path.exists(pdf_path):
            print(f"Extracting text from {pdf_path}...")
            pdf_text = extract_pdf_text(pdf_path)
        else:
            report.append(f"WARNING: No corresponding PDF file found at {pdf_path}")
        
        norm_pdf_text = normalize_text(pdf_text) if pdf_text else ""
        
        total_lines = 0
        valid_json = 0
        empty_text_count = 0
        missing_keys_count = 0
        match_count = 0
        partial_match_count = 0
        
        required_keys = ["DOC_NAME", "text", "heading", "page.no"]
        
        with open(jsonl_path, 'r', encoding='utf-8') as f:
            for line_no, line in enumerate(f, 1):
                total_lines += 1
                try:
                    data = json.loads(line)
                    valid_json += 1
                    
                    # Check keys
                    if not all(k in data for k in required_keys):
                        missing_keys_count += 1
                        
                    # Check text
                    text = data.get("text", "")
                    if not text.strip():
                        empty_text_count += 1
                        
                    # Check if text is in PDF
                    if text and norm_pdf_text:
                        norm_chunk = normalize_text(text)
                        
                        if norm_chunk in norm_pdf_text:
                            match_count += 1
                        else:
                            # Try to match a decent size chunk to see if it's partially there
                            # Sometimes PDF extraction misses spaces or joins lines weirdly
                            # If first 100 chars match, or 50% match
                            if len(norm_chunk) > 100 and norm_chunk[:100] in norm_pdf_text:
                                partial_match_count += 1
                            elif len(norm_chunk) <= 100 and len(norm_chunk) > 20 and norm_chunk[:20] in norm_pdf_text:
                                partial_match_count += 1
                                
                except json.JSONDecodeError:
                    report.append(f"Line {line_no}: Invalid JSON")
        
        report.append(f"Total entries (lines): {total_lines}")
        report.append(f"Valid JSON entries: {valid_json}")
        if missing_keys_count > 0:
            report.append(f"Entries missing required keys: {missing_keys_count}")
        if empty_text_count > 0:
            report.append(f"Entries with empty text: {empty_text_count}")
            
        if norm_pdf_text:
            exact_match_percentage = (match_count / total_lines * 100) if total_lines > 0 else 0
            total_match_percentage = ((match_count + partial_match_count) / total_lines * 100) if total_lines > 0 else 0
            
            report.append(f"Exact match count: {match_count}")
            report.append(f"Partial match count: {partial_match_count}")
            report.append(f"Total entries with matching text: {match_count + partial_match_count} ({total_match_percentage:.2f}%)")
            
            if total_match_percentage > 90:
                report.append("Quality: GOOD")
            elif total_match_percentage > 70:
                report.append("Quality: FAIR")
            else:
                report.append("Quality: POOR")
        else:
            report.append("Quality: Could not determine (missing PDF text)")
            
        report.append("")
        
    print("\nFINAL REPORT:")
    print("\n".join(report))

if __name__ == "__main__":
    main()
