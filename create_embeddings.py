
import json
import requests

# Load page-aware text chunks
with open("chunks.json", "r", encoding="utf-8") as file:
    chunks = json.load(file)

embeddings = []
batch_size = 32

# Generate embeddings using the local Ollama model
for start in range(0, len(chunks), batch_size):
    batch = chunks[start:start + batch_size]
    texts = [chunk["text"] for chunk in batch]

    response = requests.post(
        "http://127.0.0.1:11434/api/embed",
        json={
            "model": "nomic-embed-text",
            "input": texts
        },
        timeout=300
    )

    response.raise_for_status()
    embeddings.extend(response.json()["embeddings"])

    print(f"Processed {len(embeddings)} / {len(chunks)} chunks")

# Save embeddings
with open("embeddings.json", "w", encoding="utf-8") as file:
    json.dump(embeddings, file)

print("All embeddings saved successfully!")
