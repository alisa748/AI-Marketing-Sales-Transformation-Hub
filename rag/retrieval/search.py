import re
import time
import numpy as np

from collections import defaultdict
from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder
from ollama import Client
from qdrant_client import QdrantClient, models


class MarketingRetriever:

    def __init__(self):

        self.collection = "marketing_knowledge"

        self.ollama = Client(
            host="http://127.0.0.1:11434",
            timeout=300
        )

        self.qdrant = QdrantClient(
            url="http://127.0.0.1:6333",
            timeout=120
        )

        self.filter = models.Filter(
            must=[
                models.FieldCondition(
                    key="source",
                    match=models.MatchValue(
                        value="knowledge_base"
                    )
                )
            ]
        )

        self.reranker = None
        self.refresh()

    @staticmethod
    def tokenize(text):
        return re.findall(r"\b\w+\b", text.casefold())

    def refresh(self):

        self.corpus = {}
        offset = None

        while True:

            points, offset = self.qdrant.scroll(
                collection_name=self.collection,
                scroll_filter=self.filter,
                limit=100,
                offset=offset,
                with_payload=True,
                with_vectors=False
            )

            for point in points:
                self.corpus[str(point.id)] = point.payload

            if offset is None:
                break

        self.ids = list(self.corpus)

        if not self.ids:
            raise RuntimeError("Knowledge base is empty")

        self.tokens = [
            self.tokenize(
                self.corpus[i]["contextualized_text"]
            )
            for i in self.ids
        ]

        self.bm25 = BM25Okapi(self.tokens)

    def search(
        self,
        query,
        top_k=5,
        mode="rerank",
        candidate_k=20
    ):

        if mode not in {"dense", "hybrid", "rerank"}:
            raise ValueError("Invalid search mode")

        started = time.perf_counter()

        vector = self.ollama.embed(
            model="bge-m3",
            input=query,
            truncate=False
        ).embeddings[0]

        hits = self.qdrant.query_points(
            collection_name=self.collection,
            query=vector,
            using="dense",
            query_filter=self.filter,
            limit=max(top_k, candidate_k)
        ).points

        dense = [str(hit.id) for hit in hits]

        scores = {
            str(hit.id): float(hit.score)
            for hit in hits
        }

        if mode == "dense":

            ranked = dense[:top_k]

        else:

            query_tokens = self.tokenize(query)

            lexical_scores = self.bm25.get_scores(
                query_tokens
            )

            order = np.argsort(lexical_scores)[::-1]

            lexical = [
                self.ids[i]
                for i in order
                if set(query_tokens).intersection(
                    self.tokens[i]
                )
            ][:candidate_k]

            fusion = defaultdict(float)

            for ranking in [dense, lexical]:

                for rank, cid in enumerate(ranking, 1):
                    fusion[cid] += 1 / (60 + rank)

            ranked = sorted(
                fusion,
                key=fusion.get,
                reverse=True
            )

            scores = dict(fusion)

            if mode == "rerank":

                if self.reranker is None:

                    self.reranker = CrossEncoder(
                        "BAAI/bge-reranker-v2-m3",
                        max_length=1024,
                        device="cpu",
                        trust_remote_code=False,
                        model_kwargs={
                            "use_safetensors": True
                        }
                    )

                candidates = ranked[:max(10, top_k)]

                pairs = [
                    (
                        query,
                        self.corpus[cid]["contextualized_text"]
                    )
                    for cid in candidates
                ]

                if pairs:

                    predictions = self.reranker.predict(
                        pairs,
                        batch_size=4,
                        show_progress_bar=False
                    )

                    scores = {
                        cid: float(score)
                        for cid, score in zip(
                            candidates, predictions
                        )
                    }

                    ranked = sorted(
                        scores,
                        key=scores.get,
                        reverse=True
                    )

        results = []

        for rank, cid in enumerate(ranked[:top_k], 1):

            results.append({
                **self.corpus[cid],
                "chunk_id": cid,
                "rank": rank,
                "score": scores[cid],
                "search_mode": mode
            })

        return {
            "query": query,
            "mode": mode,
            "latency_sec": round(
                time.perf_counter() - started, 3
            ),
            "results": results
        }
