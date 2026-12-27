import pymupdf

pdf = pymupdf.open("AISHE_2023_24.pdf")

with open("extracted_text.txt", "w", encoding="utf-8") as output:
    for page_number, page in enumerate(pdf, start=1):
        text = page.get_text()

        if text.strip():
            output.write(f"\n--- PAGE {page_number} ---\n")
            output.write(text)

print("PDF text saved successfully!")