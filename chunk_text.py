import json
import re

# Read the extracted report while preserving page numbers
with open("extracted_text.txt", "r", encoding="utf-8") as file:
    text = file.read()

chunks = []
chunk_size = 1000
overlap = 200

# Split the report page by page
pages = re.split(r"--- PAGE (\d+) ---", text)

for i in range(1, len(pages), 2):
    page_number = int(pages[i])
    page_text = pages[i + 1]

    for start in range(0, len(page_text), chunk_size - overlap):
        chunk = page_text[start:start + chunk_size]

        if chunk.strip():
            chunks.append({
                "page": page_number,
                "text": chunk
            })

# Save page-aware chunks
with open("chunks.json", "w", encoding="utf-8") as file:
    json.dump(chunks, file, ensure_ascii=False, indent=2)

print("Total chunks created:", len(chunks))
print("Page-aware chunks saved successfully!")