import os
from pathlib import Path
import pandas as pd
import chromadb
from groq import Groq
from chromadb.utils import embedding_functions
from dotenv import load_dotenv

load_dotenv()


GROQ_API_KEY = os.getenv("GROQ_API_KEY")
FAQS_PATH = Path(__file__).parent / "resources/faq_data.csv"
COLLECTION_NAME = 'faqs'
GROQ_MODEL = "llama-3.3-70b-versatile"
EMBEDDING_FUNCTION = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


chroma_client = chromadb.Client()
groq_client = Groq(api_key= GROQ_API_KEY)



def ingest_data(path):

    if COLLECTION_NAME not in [c.name for c in chroma_client.list_collections()]:
    
        collection = chroma_client.get_or_create_collection(
            name= COLLECTION_NAME,
            embedding_function= EMBEDDING_FUNCTION
        )

        df = pd.read_csv(path)

        docs = df['question'].to_list()
        metadata = [{'answer': ans} for ans in df['answer'].to_list()]
        ids = [f"id_{i}" for i in range(len(docs))]


        collection.add(
            documents= docs,
            metadatas= metadata,
            ids = ids
        )

        print(f"FAQ data successfully ingested into Chroma collection: {COLLECTION_NAME}")
    
    else:
        print(f"Collection {COLLECTION_NAME} already exists")



def get_relevant_qa(query):

    collection = chroma_client.get_collection(name=COLLECTION_NAME)

    result = collection.query(
        query_texts= [query],
        n_results= 2
    )

    return result



def faq_chain(query):

    result = get_relevant_qa(query)

    context = " ".join([r.get('answer') for r in result['metadatas'][0]])

    answer = generate_answer(query, context)

    return answer



def generate_answer(query, context):
        
        prompt = f"""
                Given the question and context below, generate the asnwer based on the context only.
                If you don't find the answer inside the context the just say 'I don't know'.
                Do not make things up.

                Question:
                {query}

                CONTEXT:
                {context}
                
                """
        
        #call llm
        completion = groq_client.chat.completions.create(
             model= GROQ_MODEL,
             messages=[{
                  'role': "user",
                  "content": prompt
             }], 
        
        )

        return completion.choices[0].message.content
        
         


if __name__ == "__main__":
    
    query = "What's your policy on defective products?"
    
    ingest_data(path = str(FAQS_PATH))

    # result = get_relevant_qa(query= query)
    # print(result)

    answer = faq_chain(query)

    print(answer)