import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI
from pydantic import BaseModel

logger = logging.getLogger("studybuddy")

# Load .env from parent directory (v2-rag-from-scratch/)
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(env_path)

# Validate API key at startup
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY environment variable is not set")


# ============== Settings ==============

EMBEDDING_MODEL = "text-embedding-3-small"
CHAT_MODEL = "gpt-4o-mini"
CHUNK_SIZE = 120      # words per chunk (smaller = more precise retrieval)
CHUNK_OVERLAP = 20    # words shared between neighbouring chunks
TOP_K = 3             # chunks sent to the model
MIN_SCORE = 0.25      # ignore chunks less similar than this
NOT_FOUND_MESSAGE = "I couldn't find that in the study material."


# ============== RAG Implementation ==============

# Sample study material embedded directly in the code
STUDY_MATERIAL = """
Mitosis: Cell Division Explained

Mitosis is the process by which a single cell divides to produce two identical daughter cells. It is essential for growth, repair, and maintenance of living organisms. Mitosis ensures that each new cell receives an exact copy of the parent cell's genetic material.

The Phases of Mitosis

Mitosis consists of four main phases: prophase, metaphase, anaphase, and telophase. Each phase has distinct characteristics and events.

Prophase

During prophase, the chromatin condenses into visible chromosomes. Each chromosome consists of two sister chromatids joined at the centromere. The nuclear envelope begins to break down, and the mitotic spindle starts to form from the centrioles. The spindle fibers extend from the centrioles toward the center of the cell.

Metaphase

In metaphase, the chromosomes align along the cell's equator, forming what is called the metaphase plate. The spindle fibers attach to the centromeres of each chromosome. This alignment ensures that each daughter cell will receive one copy of each chromosome.

Anaphase

Anaphase begins when the sister chromatids separate at the centromere. The spindle fibers shorten, pulling the separated chromatids toward opposite poles of the cell. By the end of anaphase, each pole has a complete set of chromosomes.

Telophase

During telophase, the chromosomes arrive at the poles and begin to decondense back into chromatin. The nuclear envelope reforms around each set of chromosomes, creating two separate nuclei. The spindle fibers disassemble.

Cytokinesis

Following mitosis, cytokinesis divides the cytoplasm, producing two separate daughter cells. In animal cells, a cleavage furrow forms and pinches the cell in two. In plant cells, a cell plate forms between the two nuclei and develops into a new cell wall.

Photosynthesis: Converting Light to Energy

Photosynthesis is the process by which plants, algae, and some bacteria convert light energy into chemical energy stored in glucose. This process is fundamental to life on Earth, as it produces oxygen and forms the base of most food chains.

The Overall Equation

The overall equation for photosynthesis is: 6CO2 + 6H2O + light energy → C6H12O6 + 6O2. This means six molecules of carbon dioxide and six molecules of water, using light energy, produce one molecule of glucose and six molecules of oxygen.

Light-Dependent Reactions

The light-dependent reactions occur in the thylakoid membranes of chloroplasts. Chlorophyll and other pigments absorb light energy, which is used to split water molecules (photolysis), releasing oxygen as a byproduct. This process generates ATP and NADPH, which are energy carriers used in the next stage.

The Calvin Cycle

The Calvin Cycle, also called the light-independent reactions, occurs in the stroma of chloroplasts. It uses the ATP and NADPH from the light-dependent reactions to fix carbon dioxide into glucose. The cycle involves three main stages: carbon fixation, reduction, and regeneration of the starting molecule RuBP.

The Water Cycle

The water cycle, also known as the hydrological cycle, describes the continuous movement of water on, above, and below Earth's surface. It is driven primarily by solar energy and gravity.

Evaporation and Transpiration

Water evaporates from oceans, lakes, and rivers when heated by the sun. Plants also release water vapor through transpiration from their leaves. This water vapor rises into the atmosphere.

Condensation

As water vapor rises and cools, it condenses around tiny particles in the atmosphere to form clouds. This process releases heat energy into the atmosphere.

Precipitation

When water droplets in clouds become too heavy, they fall as precipitation—rain, snow, sleet, or hail. Precipitation replenishes surface water and groundwater supplies.

Collection and Runoff

Precipitation collects in oceans, lakes, rivers, and underground aquifers. Some water flows over land as runoff, eventually returning to larger bodies of water. The cycle then repeats continuously.
"""


class SimpleVectorDB:
    def __init__(self):
        self.vectors: list[np.ndarray] = []
        self.texts: list[str] = []
        self.metadata: list[dict] = []

    def add(self, vector: list[float], text: str, meta: dict):
        v = np.array(vector, dtype=np.float32)
        v /= np.linalg.norm(v)          # normalise once, so search is a plain dot product
        self.vectors.append(v)
        self.texts.append(text)
        self.metadata.append(meta)

    def search(self, query_vector: list[float], k: int = 5) -> list[dict]:
        if not self.vectors:
            return []

        query = np.array(query_vector, dtype=np.float32)
        query /= np.linalg.norm(query)

        matrix = np.vstack(self.vectors)      # shape: (n_chunks, dims)
        similarities = matrix @ query         # cosine similarity for every chunk at once

        top_k = np.argsort(similarities)[-k:][::-1]

        return [
            {
                "text": self.texts[i],
                "metadata": self.metadata[i],
                "score": float(similarities[i]),
            }
            for i in top_k
        ]


def chunk_text(
    text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP
) -> list[str]:
    words = text.split()
    step = chunk_size - overlap
    return [
        " ".join(words[i : i + chunk_size])
        for i in range(0, len(words), step)
    ]


# Initialize vector database and OpenAI client
vector_db = SimpleVectorDB()
client = OpenAI(api_key=OPENAI_API_KEY)


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Embed many texts in ONE API call."""
    response = client.embeddings.create(model=EMBEDDING_MODEL, input=texts)
    return [item.embedding for item in response.data]


def embed_text(text: str) -> list[float]:
    return embed_texts([text])[0]


def index_document(text: str, doc_name: str):
    chunks = chunk_text(text)
    embeddings = embed_texts(chunks)      # one call for all chunks

    for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
        vector_db.add(embedding, chunk, {"doc_name": doc_name, "chunk_id": i})


def index_study_material() -> int:
    """Index the built-in study material (only once)."""
    if vector_db.vectors:
        return len(vector_db.vectors)

    index_document(STUDY_MATERIAL, "study-guide")
    return len(vector_db.vectors)


def retrieve_context(query: str, k: int = TOP_K) -> str:
    index_study_material()

    query_embedding = embed_text(query)
    results = vector_db.search(query_embedding, k=k)

    # Keep only chunks that are actually relevant
    results = [r for r in results if r["score"] >= MIN_SCORE]

    context_parts = [
        f"[From {r['metadata']['doc_name']}, part {r['metadata']['chunk_id']}]:\n{r['text']}"
        for r in results
    ]
    return "\n\n".join(context_parts)


SYSTEM_INSTRUCTIONS = f"""You are StudyBuddy, a helpful tutoring assistant.

Answer the student's question using ONLY the provided context.
Be clear and thorough, and cite which document you're referencing.
If the answer is not in the context, reply exactly: "{NOT_FOUND_MESSAGE}"
"""


def answer_question(question: str) -> str:
    context = retrieve_context(question)

    # Nothing relevant found: skip the model call entirely (saves cost, avoids guessing)
    if not context:
        return NOT_FOUND_MESSAGE

    user_input = f"""Context:
{context}

Question: {question}"""

    response = client.responses.create(
        model=CHAT_MODEL,
        instructions=SYSTEM_INSTRUCTIONS,
        input=user_input,
    )

    return response.output_text


# ============== FastAPI App ==============

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: index study materials when the server starts
    index_study_material()
    yield
    # Shutdown: nothing to clean up (add cleanup code here if needed)


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # restrict to your frontend's URL in production
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str


@app.get("/api/status")
def get_status():
    """Check indexing status."""
    return {
        "indexing_complete": len(vector_db.vectors) > 0,
        "chunks_in_db": len(vector_db.vectors),
    }


@app.post("/api/chat")
def chat(request: ChatRequest):
    try:
        reply = answer_question(request.message)
        return {"reply": reply}

    except Exception:
        logger.exception("Chat request failed")   # full details go to the server log
        raise HTTPException(status_code=500, detail="Something went wrong. Please try again.")
