from google.genai import types

from gemini.gemini_client import gemini_client

def generate_manual_vector(text):
    try:
        result = gemini_client.models.embed_content(
            model="gemini-embedding-001", 
            contents=text,
            config=types.EmbedContentConfig(task_type="RETRIEVAL_QUERY") # RETRIEVAL_DOCUMENT or RETRIEVAL_QUERY
        )
        
        vector = result.embeddings[0].values
        print(f"\n✅ Success for '{text}':")
        print(f"Dimensions: {len(vector)}")
        print(f"SQL Ready Vector: \n[{', '.join(map(str, vector))}]")
        
    except Exception as e:
        print(f"❌ Error: {e}")

# Replace below text for generating other vectors
# generate_manual_vector("Chili Pepper")
generate_manual_vector("Green Pepper")
