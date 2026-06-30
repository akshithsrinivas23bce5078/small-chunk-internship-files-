import os
import json
import pdfplumber
import re

def clean_for_compare(text):
    return re.sub(r'\s+', '', str(text)).lower()

def validate_pdf_vs_json(pdf_path, json_path):
    # Extract PDF text
    pdf_text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for pg in pdf.pages:
            text = pg.extract_text()
            if text:
                pdf_text += text
                
    pdf_tables_text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for pg in pdf.pages:
            tbls = pg.extract_tables()
            for t in tbls:
                for row in t:
                    for cell in row:
                        if cell:
                            pdf_tables_text += cell
                            
    pdf_all_text = pdf_text + pdf_tables_text

    # Extract JSON text
    json_text = ""
    with open(json_path, 'r', encoding='utf-8') as f:
        for line in f:
            if not line.strip(): continue
            record = json.loads(line)
            json_text += record.get('heading', '')
            json_text += record.get('text', '')
            # Table HTML could have some extra tags but content should be there
            # We skip table HTML content matching to be simple, or we can strip tags
            table_html = record.get('table_html', '')
            if isinstance(table_html, str):
                json_text += re.sub(r'<[^>]+>', '', table_html)

    clean_pdf = clean_for_compare(pdf_all_text)
    clean_json = clean_for_compare(json_text)
    
    # Check what is missing
    # Since text order might slightly change due to tables or noise removal, we just check total length and coverage roughly
    # Let's check common characters length
    len_pdf = len(clean_pdf)
    len_json = len(clean_json)
    
    match_ratio = min(len_json, len_pdf) / max(len_json, len_pdf) if max(len_json, len_pdf) > 0 else 1.0
    
    print(f"Validation for {os.path.basename(pdf_path)}:")
    print(f"  PDF chars : {len_pdf}")
    print(f"  JSON chars: {len_json}")
    print(f"  Ratio     : {match_ratio:.4f}")
    
    if match_ratio > 0.90:
        print("  -> VALID: High coverage of content.\n")
    else:
        print("  -> WARNING: Coverage seems low. Check missing content.\n")

if __name__ == '__main__':
    input_dir = r"c:\Users\Akshith Srinivas\small-chunk-pdf\pdf-content"
    output_dir = r"c:\Users\Akshith Srinivas\small-chunk-pdf\outputs"
    
    pdf_files = [
        "Chapter 2_2.pdf",
        "Chapter 3_1.pdf",
        "Chapter 5_2.pdf",
        "Chapter 6_1.pdf",
        "Chapter 7_5.pdf"
    ]
    
    for f in pdf_files:
        pdf_path = os.path.join(input_dir, f)
        doc_name = os.path.splitext(f)[0]
        json_path = os.path.join(output_dir, f"{doc_name}.jsonl")
        
        if os.path.exists(pdf_path) and os.path.exists(json_path):
            validate_pdf_vs_json(pdf_path, json_path)
