import chromadb

collection = chromadb.PersistentClient(path="chroma_db").get_collection("shop_docs")

question = input("Question: ")
found = collection.query(query_texts=[question], n_results=8)          # top 8 chunks

for i, (doc, meta, dist) in enumerate(zip(found["documents"][0],
                                           found["metadatas"][0],
                                           found["distances"][0]), start=1):
    has_word = "frankfurter" in doc.lower()                             # is the word in this chunk?
    print(f"{i}. {meta['source']}  distance={dist:.3f}  frankfurter={has_word}")