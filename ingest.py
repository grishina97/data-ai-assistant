from pathlib import Path
import chromadb

# 1. Open (or create) the local vector database in the folder chroma_db
client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_or_create_collection("shop_docs")   # like a table for text chunks


# 2. Function that splits one long text into smaller chunks
def split_into_chunks(text, max_chars=800):
    chunks = []
    current = ""
    for paragraph in text.split("\n\n"):                 # paragraphs are separated by an empty line
        if current and len(current) + len(paragraph) > max_chars:
            chunks.append(current.strip())               # current chunk is full -> save it
            current = ""
        current += paragraph + "\n\n"                    # add paragraph to the current chunk
    if current.strip():
        chunks.append(current.strip())                   # save the last chunk
    return chunks


# 3. Read every file in data/docs and split it into chunks
ids, texts, sources = [], [], []
for path in Path("data/docs").glob("*"):
    text = path.read_text(encoding="utf-8")              # read the whole file as text
    for i, chunk in enumerate(split_into_chunks(text)):
        ids.append(f"{path.name}-{i}")                   # unique id, e.g. README.md-0
        texts.append(chunk)
        sources.append({"source": path.name})            # remember which file the chunk came from

# 4. Save the chunks into Chroma (it creates the embeddings automatically)
collection.upsert(ids=ids, documents=texts, metadatas=sources)   # upsert = like MERGE, no duplicates on rerun

print(f"Loaded {len(texts)} chunks from {len(set(s['source'] for s in sources))} files")