import pdfplumber
import sys

def test_extract_tables(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        for i, pg in enumerate(pdf.pages):
            # Try different table settings
            tbls_default = pg.extract_tables()
            
            # Text based table settings (for borderless tables)
            settings = {
                "vertical_strategy": "text",
                "horizontal_strategy": "text"
            }
            tbls_text = pg.extract_tables(table_settings=settings)
            
            if tbls_default:
                print(f"Page {i+1}: Default found {len(tbls_default)} tables")
            if tbls_text:
                print(f"Page {i+1}: Text strategy found {len(tbls_text)} tables")

if __name__ == "__main__":
    test_extract_tables(r"c:\Users\Akshith Srinivas\small-chunk-pdf\pdf-content\Chapter 6_1.pdf")
