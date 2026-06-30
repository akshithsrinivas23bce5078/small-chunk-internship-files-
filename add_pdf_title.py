import json
import glob
import os

def main():
    outputs_dir = r"c:\Users\Akshith Srinivas\small-chunk-pdf\outputs"
    for filepath in glob.glob(os.path.join(outputs_dir, "*.jsonl")):
        print(f"Processing {filepath}...")
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
        out_lines = []
        for line in lines:
            if not line.strip(): continue
            chunk = json.loads(line)
            if "DOC_NAME" in chunk:
                # Insert pdf_title after doc_id or just at the end
                # To keep it neat, we'll recreate the dict
                new_chunk = {}
                for k, v in chunk.items():
                    new_chunk[k] = v
                    if k == "DOC_NAME":
                        new_chunk["pdf_title"] = chunk["DOC_NAME"] + ".pdf"
            else:
                new_chunk = chunk
                new_chunk["pdf_title"] = os.path.basename(filepath).replace('.jsonl', '.pdf')
                
            out_lines.append(json.dumps(new_chunk, ensure_ascii=False) + "\n")
            
        with open(filepath, 'w', encoding='utf-8') as f:
            f.writelines(out_lines)
            
    print("Added pdf_title to all files.")

if __name__ == "__main__":
    main()
