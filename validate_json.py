import os
import json
import re

def normalize_text(text):
    # Remove all non-alphanumeric characters and convert to lowercase for robust matching
    return re.sub(r'\W+', '', text).lower()

def main():
    base_dir = r"c:\Users\Akshith Srinivas\small-chunk-pdf"
    outputs_dir = os.path.join(base_dir, "outputs")
    
    # Get all jsonl files
    jsonl_files = [f for f in os.listdir(outputs_dir) if f.endswith('.jsonl')]
    
    report = []
    
    for j_file in jsonl_files:
        jsonl_path = os.path.join(outputs_dir, j_file)
        base_name = j_file.replace('.jsonl', '')
        pdf_txt_path = os.path.join(base_dir, f"{base_name}.pdf.txt")
        
        report.append(f"--- Validating {j_file} ---")
        
        # Check if corresponding pdf txt exists
        pdf_text = ""
        if os.path.exists(pdf_txt_path):
            with open(pdf_txt_path, 'r', encoding='utf-8', errors='ignore') as f:
                pdf_text = f.read()
        else:
            report.append(f"WARNING: No corresponding PDF text file found at {pdf_txt_path}")
            # we will still validate json structure
        
        norm_pdf_text = normalize_text(pdf_text) if pdf_text else ""
        
        total_lines = 0
        valid_json = 0
        empty_text_count = 0
        missing_keys_count = 0
        match_count = 0
        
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
                        # We require the chunk to be a substring of the full pdf text, or at least a significant part of it.
                        if norm_chunk in norm_pdf_text:
                            match_count += 1
                        else:
                            # Try matching first 50 chars to see if it's partially there
                            if len(norm_chunk) > 50 and norm_chunk[:50] in norm_pdf_text:
                                match_count += 1
                            elif len(norm_chunk) <= 50 and len(norm_chunk) > 0:
                                # if it's very short, just see if it's there
                                pass
                                
                except json.JSONDecodeError:
                    report.append(f"Line {line_no}: Invalid JSON")
        
        report.append(f"Total entries (lines): {total_lines}")
        report.append(f"Valid JSON entries: {valid_json}")
        if missing_keys_count > 0:
            report.append(f"Entries missing required keys: {missing_keys_count}")
        if empty_text_count > 0:
            report.append(f"Entries with empty text: {empty_text_count}")
            
        if norm_pdf_text:
            match_percentage = (match_count / total_lines * 100) if total_lines > 0 else 0
            report.append(f"Entries where text matches PDF content: {match_count} ({match_percentage:.2f}%)")
            if match_percentage > 90:
                report.append("Quality: GOOD")
            elif match_percentage > 70:
                report.append("Quality: FAIR")
            else:
                report.append("Quality: POOR")
        else:
            report.append("Quality: Could not determine (missing PDF text)")
            
        report.append("")
        
    print("\n".join(report))

if __name__ == "__main__":
    main()
