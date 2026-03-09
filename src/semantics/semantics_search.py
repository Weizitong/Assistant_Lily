import logging
from google.genai import types

from database.common.sql_client import sql_executor
from gemini.gemini_client import gemini_client

# Configure logging
logger = logging.getLogger(__name__)

TOP_K = 5
STRONG_RELATIONSHIP_THRESHOLD = 0.75
WEAK_RELATIONSHIP_THRESHOLD = 0.7
MODEL = "gemini-embedding-001"

def calculate_vectors(text: str, is_query: bool):
    task_type = "RETRIEVAL_QUERY" if is_query else "RETRIEVAL_DOCUMENT"
    result = gemini_client.models.embed_content(
        model=MODEL,
        contents=text,
        config=types.EmbedContentConfig(task_type=task_type)
    )

    return result.embeddings[0].values

def semantics_search(text: str):
    """
    Entry function for semantics search
    """
    # Even the exact same text, the Cosine similarity will be around 0.82. Therefore,
    # 0.75 is a reasonable threshold to filter out irrelevant results.
    result = semantics_search_internal(text, STRONG_RELATIONSHIP_THRESHOLD, TOP_K)
    if not result:
        logger.warning("No strongly related items found, relaxing the threshold to find weakly related items...")
        result = semantics_search_internal(text, WEAK_RELATIONSHIP_THRESHOLD, TOP_K)
    
    if not result:
        logger.warning("No related items found even with relaxed threshold.")
        return None
    
    return result

def semantics_search_internal(text: str, threshold: float, top_k: int):
    """
    Semantics search implementation using vector database approach.
    """
    vectors = calculate_vectors(text, is_query=True)
    vector_str = "[" + ",".join(map(str, vectors)) + "]"
    sql = """
        SELECT i.item_name, v.score
        FROM inventory i
        CROSS JOIN LATERAL (SELECT (1 - (i.embedding <=> %s))) AS v(score)
        WHERE v.score > %s
        ORDER BY v.score DESC
        LIMIT %s;
    """
    top_k_result = sql_executor(sql, (vector_str, threshold, top_k))
    return top_k_result
