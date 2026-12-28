from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()                                   # load the API key from the .env file
llm = OpenAI()                                  # create the OpenAI client

question = input("Your question: ")             # wait until you type a question in the terminal

response = llm.chat.completions.create(         # send the question to the model
    model="gpt-4o-mini",                        # small, fast and cheap model
    max_tokens=200,                             # maximum length of the answer
    messages=[{"role": "user", "content": question}],   # use your question instead of fixed text
)
print(response.choices[0].message.content)      # print the text of the answer