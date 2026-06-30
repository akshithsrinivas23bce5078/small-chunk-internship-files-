import pdfplumber
import os

def extract_images(pdf_path, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    with pdfplumber.open(pdf_path) as pdf:
        img_count = 0
        for i, page in enumerate(pdf.pages):
            for j, img in enumerate(page.images):
                img_count += 1
                try:
                    bbox = (img["x0"], img["top"], img["x1"], img["bottom"])
                    cropped = page.crop(bbox)
                    obj = cropped.to_image(resolution=300)
                    out_path = os.path.join(output_dir, f"page_{i+1}_img_{j+1}.png")
                    obj.save(out_path, format="PNG")
                    print(f"Saved {out_path}")
                except Exception as e:
                    print(f"Failed on page {i+1} img {j+1}: {e}")

if __name__ == "__main__":
    extract_images(r"c:\Users\Akshith Srinivas\small-chunk-pdf\pdf-content\Chapter 6_1.pdf", r"c:\Users\Akshith Srinivas\small-chunk-pdf\extracted_tables")
