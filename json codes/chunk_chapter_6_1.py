import os
import re
import json
import uuid
import pdfplumber

def clean_text(text):
    return re.sub(r'\s+', ' ', str(text)).strip()

def tbl_html(table):
    if not table: return ""
    html = ["<table border='1'>"]
    for row in table:
        html.append("<tr>")
        for cell in row:
            html.append(f"<td>{clean_text(cell or '')}</td>")
        html.append("</tr>")
    html.append("</table>")
    return "".join(html)

def tbl_markdown(table):
    if not table: return ""
    md = []
    for i, row in enumerate(table):
        clean_row = [clean_text(cell or '').replace('|', '-') for cell in row]
        md.append("| " + " | ".join(clean_row) + " |")
        if i == 0:
            md.append("|" + "|".join([" --- "] * len(row)) + "|")
    return "\n".join(md)

def process_pdf(pdf_path, output_path, doc_name):
    doc_id = f"DOC-{uuid.uuid4().hex[:10].upper()}"
    
    pages = []
    with pdfplumber.open(pdf_path) as pdf:
        for pg in pdf.pages:
            pnum = pg.page_number
            tbls = pg.extract_tables() or []
            found_tables = pg.find_tables()
            bboxes = [t.bbox for t in found_tables]
            
            def is_outside_bboxes(obj):
                if obj.get('object_type') == 'char':
                    for bbox in bboxes:
                        x0, top, x1, bottom = bbox
                        cx = (obj['x0'] + obj['x1']) / 2
                        cy = (obj['top'] + obj['bottom']) / 2
                        if x0 <= cx <= x1 and top <= cy <= bottom:
                            return False
                return True
                
            clean_page = pg.filter(is_outside_bboxes)
            raw = clean_page.extract_text() or ''
            
            lines = [l.strip() for l in raw.split('\n') if l.strip()]
            
            tbl_data = []
            for t in tbls:
                if t:
                    tbl_data.append({
                        'raw': t,
                        'html': tbl_html(t),
                        'markdown': tbl_markdown(t)
                    })
            
            pages.append({'pnum': pnum, 'lines': lines, 'tables': tbl_data})

    records = []
    
    # Regexes
    RE_CHAPTER = re.compile(r'^CHAPTER\s+(\d+)\s*[:\-]\s*(.*)', re.IGNORECASE)
    RE_HEADING = re.compile(r'^(\d+\.\d+(?:\.\d+)*)\s+(.*[a-zA-Z].*)')
    
    # State
    cur_chapter = ""
    cur_title = ""
    cur_heading = ""
    
    buf_txt = []
    sp = 1
    
    def flush(ep):
        text = ' '.join(buf_txt).strip()
        if not text and not cur_heading:
            return
            
        records.append({
            'DOC_NAME': doc_name,
            'doc_id': doc_id,
            'chapter': cur_chapter,
            'title': cur_title,
            'heading': cur_heading,
            'text': text,
            'page.no': f"({sp}-{ep})",
            '_pnum': sp,
            'tables_html': [],
            'tables_md': []
        })
        buf_txt.clear()
        
    for pg in pages:
        pnum = pg['pnum']
        lines = pg['lines']
        
        for line in lines:
            m_chap = RE_CHAPTER.match(line)
            if m_chap:
                ch_num = m_chap.group(1)
                ch_title = m_chap.group(2).strip()
                if not cur_chapter:
                    cur_chapter = f"Chapter {ch_num}"
                if not cur_title and ch_title:
                    cur_title = ch_title
                continue

            m_head = RE_HEADING.match(line)
            if m_head:
                flush(pnum)
                sp = pnum
                cur_heading = line.strip()
                continue
                
            if "Part C: Management CHAPTER" in line:
                m_chap_inline = re.search(r'CHAPTER\s+(\d+)[:\s]*(.*)', line, re.IGNORECASE)
                if m_chap_inline:
                    if not cur_chapter:
                        cur_chapter = f"Chapter {m_chap_inline.group(1)}"
                    title_part = m_chap_inline.group(2).strip()
                    if not cur_title and title_part:
                        cur_title = title_part
                continue
                
            if re.match(r'^\d+\s*-\s*\d+$', line):
                continue

            buf_txt.append(line)

    flush(pages[-1]['pnum'])
    
    for r in records:
        if not r['chapter']:
            r['chapter'] = "Unknown Chapter"
        if not r['title']:
            r['title'] = "Unknown Title"
            
    # Assign tables
    for pg in pages:
        pnum = pg['pnum']
        tbl_data = pg['tables']
        if not tbl_data: continue
        
        page_records = [r for r in records if r['_pnum'] <= pnum]
        if page_records:
            for t in tbl_data:
                page_records[-1]['tables_html'].append(t['html'])
                page_records[-1]['tables_md'].append(t['markdown'])
                
    # Cleanup and format output
    for r in records:
        if r['tables_md']:
            md_content = '\n\n'.join(r['tables_md'])
            if r['text']:
                r['text'] += '\n\n' + md_content
            else:
                r['text'] = md_content
                
        r['table_html'] = ' '.join(r['tables_html'])
        r['has_table'] = bool(r['table_html'])
        if not r['has_table']:
            r['table_html'] = {}
        del r['tables_html']
        del r['tables_md']
        del r['_pnum']

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
            
    print(f"Processed {doc_name}: {len(records)} chunks generated.")

if __name__ == '__main__':
    input_pdf = r"c:\Users\Akshith Srinivas\small-chunk-pdf\pdf-content\Chapter 6_1.pdf"
    output_json = r"c:\Users\Akshith Srinivas\small-chunk-pdf\outputs\Chapter 6_1.jsonl"
    
    if os.path.exists(input_pdf):
        process_pdf(input_pdf, output_json, "Chapter 6_1")
    else:
        print(f"File not found: {input_pdf}")
