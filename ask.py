import chromadb
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()                                                   # load the API key from .env
llm = OpenAI()                                                  # OpenAI client
collection = chromadb.PersistentClient(path="chroma_db").get_collection("shop_docs")   # open our chunks

SYSTEM_PROMPT = (                                               # rules for the model, in one place
    "Answer only from the provided context. "
    "If the answer is not in the context, say you don't know. "
    "Use the exact names from the context: tools, APIs, models, tests. "   # be specific, no generic answers
    "Mention the source file."
)


def ask(question, n_results=8):                 # search 8 chunks: the Frankfurter chunk was 7th
    """Find relevant chunks for the question and return the model's answer and source files."""
    # 1. Search: find the chunks most similar to the question
    found = collection.query(query_texts=[question], n_results=n_results)
    chunks = found["documents"][0]                              # the texts of the chunks
    files = [m["source"] for m in found["metadatas"][0]]        # which file each chunk came from

    # 2. Build the context: chunks together, each with its file name
    context = "\n\n---\n\n".join(f"[{f}]\n{c}" for f, c in zip(files, chunks))

    # 3. Ask the model: rules + context + question
    response = llm.chat.completions.create(
        model="gpt-4o-mini",
        max_tokens=500,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ],
    )
    return response.choices[0].message.content, files          # return the answer and the sources


# This part runs only when you start the file directly: python ask.py
if __name__ == "__main__":
    question = input("Your question: ")                         # type a question in the terminal
    answer, files = ask(question)                               # call our function
    print("\nSources:", files)
    print("\nAnswer:", answer)