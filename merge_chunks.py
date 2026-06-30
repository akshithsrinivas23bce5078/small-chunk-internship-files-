import json
import os
import glob
import re

def get_prefix(heading):
    m = re.match(r'^(\d+\.\d+)', heading)
    if m:
        return m.group(1)
    m2 = re.match(r'^(\d+)', heading)
    if m2:
        return m2.group(1)
    return heading.strip()

def parse_pages(page_str):
    m = re.match(r'\((\d+)-(\d+)\)', page_str)
    if m:
        return int(m.group(1)), int(m.group(2))
    return None, None

def merge_chunks(chunks):
    first = chunks[0]
    
    # Text
    text_parts = [first["text"]]
    for chunk in chunks[1:]:
        text_parts.append(chunk["heading"] + "\n" + chunk["text"])
        
    # Pages
    min_start, max_end = None, None
    for chunk in chunks:
        s, e = parse_pages(chunk.get("page.no", ""))
        if s is not None and e is not None:
            if min_start is None or s < min_start:
                min_start = s
            if max_end is None or e > max_end:
                max_end = e
                
    page_no = f"({min_start}-{max_end})" if min_start is not None else first.get("page.no", "")
    
    # Table HTML
    table_htmls = []
    has_table = False
    for chunk in chunks:
        if chunk.get("has_table"):
            has_table = True
            th = chunk.get("table_html")
            if th and isinstance(th, str):
                table_htmls.append(th)
                
    table_html = "\n<br>\n".join(table_htmls) if table_htmls else {}
    if not table_htmls and has_table:
        # Some had has_table but no string, fallback
        table_html = {}
        
    merged = {
        "DOC_NAME": first.get("DOC_NAME"),
        "doc_id": first.get("doc_id"),
        "chapter": first.get("chapter"),
        "title": first.get("title"),
        "heading": first.get("heading"),
        "text": "\n\n".join(text_parts),
        "page.no": page_no,
        "table_html": table_html,
        "has_table": has_table
    }
    return merged

def process_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    groups = []
    current_group = []
    current_prefix = None
    
    for line in lines:
        if not line.strip(): continue
        chunk = json.loads(line)
        heading = chunk.get("heading", "")
        prefix = get_prefix(heading)
        
        if current_prefix is None:
            current_prefix = prefix
            current_group.append(chunk)
        elif prefix == current_prefix:
            current_group.append(chunk)
        else:
            groups.append(current_group)
            current_prefix = prefix
            current_group = [chunk]
            
    if current_group:
        groups.append(current_group)
        
    out_lines = []
    for g in groups:
        merged = merge_chunks(g)
        out_lines.append(json.dumps(merged, ensure_ascii=False) + "\n")
        
    with open(filepath, 'w', encoding='utf-8') as f:
        f.writelines(out_lines)

def main():
    outputs_dir = r"c:\Users\Akshith Srinivas\small-chunk-pdf\outputs"
    for filepath in glob.glob(os.path.join(outputs_dir, "*.jsonl")):
        print(f"Processing {filepath}...")
        process_file(filepath)
    print("Done!")

if __name__ == "__main__":
    main()
