import json

with open("chunks.json", "r", encoding="utf-8") as file:
    chunks = json.load(file)

for chunk in chunks:
    if chunk["page"] == 49:
        print("\n" + "=" * 50)
        print("PAGE:", chunk["page"])
        print("=" * 50)
        print(chunk["text"])