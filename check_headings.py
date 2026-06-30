import os
import json

def check_missing_headings():
    base_dir = r"c:\Users\Akshith Srinivas\small-chunk-pdf"
    outputs_dir = os.path.join(base_dir, "outputs")
    
    jsonl_files = [f for f in os.listdir(outputs_dir) if f.endswith('.jsonl')]
    
    for j_file in jsonl_files:
        jsonl_path = os.path.join(outputs_dir, j_file)
        
        missing_headings = 0
        total_lines = 0
        
        with open(jsonl_path, 'r', encoding='utf-8') as f:
            for line_no, line in enumerate(f, 1):
                data = json.loads(line)
                heading = data.get("heading", "")
                if not heading.strip():
                    missing_headings += 1
                total_lines += 1
                
        print(f"{j_file}: {missing_headings} missing headings out of {total_lines} total lines.")

if __name__ == "__main__":
    check_missing_headings()
