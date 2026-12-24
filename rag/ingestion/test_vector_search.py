from uuid import NAMESPACE_URL, uuid5

from ollama import Client
from qdrant_client import QdrantClient, models

COLLECTION = "marketing_knowledge"
MODEL = "bge-m3"

ollama = Client(host="http://127.0.0.1:11434")
qdrant = QdrantClient(url="http://127.0.0.1:6333")

documents = [
    {
        "title": "Перенос мобильного номера",
        "category": "telecom",
        "text": "MNP позволяет абонентам сменить мобильного оператора с сохранением номера."
    },
    {
        "title": "Оптимизация клиентского пути",
        "category": "product-marketing",
        "text": "Сокращение количества шагов оформления заявки может повысить конверсию клиентского пути."
    },
    {
        "title": "Привлечение новых абонентов",
        "category": "growth-marketing",
        "text": "Специальные тарифы и бонусы могут стимулировать переход клиентов от конкурирующих операторов."
    },
    {
        "title": "Экономика привлечения клиентов",
        "category": "sales-analytics",
        "text": "CAC показывает среднюю стоимость привлечения нового клиента."
    },
    {
        "title": "ИИ-трансформация маркетинга",
        "category": "ai-transformation",
        "text": "ИИ-агенты могут автоматизировать конкурентный анализ, обработку данных и формирование маркетинговых гипотез."
    }
]

print("Connecting to Qdrant...")
qdrant.get_collection(COLLECTION)

print("Generating embeddings...")
vectors = ollama.embed(
    model=MODEL,
    input=[doc["text"] for doc in documents]
).embeddings

assert len(vectors) == len(documents)
assert all(len(vector) == 1024 for vector in vectors)

points = []

for doc, vector in zip(documents, vectors):
    point_id = str(uuid5(
        NAMESPACE_URL,
        "synthetic-test:" + doc["title"]
    ))

    points.append(
        models.PointStruct(
            id=point_id,
            vector={"dense": vector},
            payload={
                **doc,
                "source": "synthetic_test",
                "embedding_model": MODEL
            }
        )
    )

qdrant.upsert(
    collection_name=COLLECTION,
    points=points,
    wait=True
)

print(f"Uploaded points: {len(points)}")

query = "Как привлечь клиентов других мобильных операторов?"

query_vector = ollama.embed(
    model=MODEL,
    input=query
).embeddings[0]

results = qdrant.query_points(
    collection_name=COLLECTION,
    query=query_vector,
    using="dense",
    query_filter=models.Filter(
        must=[
            models.FieldCondition(
                key="source",
                match=models.MatchValue(value="synthetic_test")
            )
        ]
    ),
    limit=3,
    with_payload=True
).points

print(f"\nQuery: {query}\n")

for rank, result in enumerate(results, start=1):
    print(f"{rank}. Score: {result.score:.4f}")
    print(f"Title: {result.payload['title']}")
    print(f"Text: {result.payload['text']}")
    print()

print("Vector search test completed.")
