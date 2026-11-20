"""Task 47: retrieval measured on its own, with no model and no mandate list.

Each key step's text (scenario file, English and Arabic) goes to the retriever within the documents of the step's
agent, as Agent.retrieve sends it; the top 8 chunk ids are the measurement. eval.py scores them against the keys.

Two embedders: the shipped all-MiniLM-L6-v2 (kb_main in data/chromadb, from `kb ingest`) and a multilingual one in
kb/index-bilingual/ (`retrieval-index`, git-ignored, never read by an agent, a run or the gate). The top-8 lists are
committed in eval/retrieval.json: CI holds neither index, so it recomputes the figures from the lists, the way a replay
reads a recorded log, and inputs_hash fails closed if the chunks, the queries or the document scope moved. `eval`
re-measures whichever index is on disk. The bilingual index stores its query vectors, so `eval` needs no
sentence-transformers.

Task 50 adds, each under its own name in the record and in no scored run: `bm25` (plain code, no index), `e5-base` and
`bge-m3` (each its own index in a sub-folder of kb/index-bilingual/), and `hybrid-e5-base`, `hybrid-bge-m3` (reciprocal
rank fusion of bm25 and that index). Rebuilding e5-small replaces kb/index-bilingual/, sub-folders included.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import shutil
import sys
import time
from collections import Counter
from functools import lru_cache
from importlib import metadata
from pathlib import Path
from statistics import median
from typing import Any, Callable

from onyx import context, data, kb
from onyx.agents import AGENTS
from onyx.agents.base import ChromaRetriever, HybridRetriever, Retriever, chunk_id
from onyx.runs import LANGS, SCENARIOS, RetrieverRefused

K = 8
RECORD = kb.REPO / "eval" / "retrieval.json"
BILINGUAL_DIR = kb.KB_DIR / "index-bilingual"
META = "meta.json"
COLLECTION = "kb_main"
SHIPPED = "all-MiniLM-L6-v2"
# Order Task 47, in the order to try. The e5 cards ask for these prefixes; bge-m3 takes none.
MODELS = {"intfloat/multilingual-e5-base": ("query: ", "passage: "),
          "intfloat/multilingual-e5-small": ("query: ", "passage: "),
          "BAAI/bge-m3": ("", "")}
BUILD_LIMIT_SECONDS = 30 * 60
NOT_BUILT = "bilingual index not built"
SHIPPED_NOT_BUILT = "shipped index not built"
Encoder = Callable[[list[str]], list[list[float]]]
# Task 50: the record's name of each further dense index, which is also its sub-folder of BILINGUAL_DIR.
DENSE = {"e5-base": "intfloat/multilingual-e5-base", "bge-m3": "BAAI/bge-m3"}
BM25 = "bm25"
# In the order results.md prints them, after the shipped and bilingual sections.
ADDED = (BM25, *DENSE, *(f"hybrid-{name}" for name in DENSE))
TARGET = {"en": 0.40, "ar": 0.30}  # Fable, 2026-11-05, set before any measurement
# Final order 6: bge-m3 over the clause with context in front (onyx/context.py), each its own index folder and
# record section; their fusions with bm25; the reranker rows on the picked index. A tuning set from now on.
CONTEXT_VARIANTS = tuple(context.VARIANTS)
CONTEXT_MODEL = DENSE["bge-m3"]
RERANKER = "BAAI/bge-reranker-v2-m3"
RERANK_DEPTH = 30
RERANK_MAX_TOKENS = 512  # the model card's max_length
KEEP_SECONDS = 3.0  # Fable, final order 6 part C
PICK_CANDIDATES = ("bge-m3", *CONTEXT_VARIANTS)
RERANK_PREFIXES = ("rerank30-", "rerankall-")  # the reranker on the picked index: its top 30, the whole scope
HELDOUT = kb.REPO / "eval" / "retrieval-heldout.json"
BM25_K1, BM25_B = 1.5, 0.75
_ALEF_TAA_YAA_TATWEEL = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ة": "ه", "ى": "ي", "ـ": None})
_DIACRITICS = re.compile("[ً-ٰٟ]")
_LETTERS = re.compile(r"[^\W\d_]+")


class StaleMeasurement(RuntimeError):
    """The recorded lists, or an index on disk, are of other chunks, queries or document scope."""


def normalize_ar(text: str) -> str:
    """Alef variants to bare alef, taa marbuta to haa, alef maqsura to yaa; diacritics and tatweel gone."""
    return _DIACRITICS.sub("", text.translate(_ALEF_TAA_YAA_TATWEEL))


def tokenize(text: str) -> list[str]:
    """Lowercase, normalised, letters only. Normalised before the split: a diacritic is not a letter and would cut a
    word in two."""
    return _LETTERS.findall(normalize_ar(text.lower()))


class BM25Retriever:
    """Okapi BM25 over text_en and text_ar as two fields of one document: their tokens are counted together and the
    length is both. Term statistics are of the whole corpus; a query searches within the agent's documents, and a chunk
    sharing no term with it is not returned, so a list can be shorter than k. Same signature as ChromaRetriever."""

    def __init__(self, chunks: list[dict[str, Any]] | None = None) -> None:
        self.chunks = list(kb.iter_chunks()) if chunks is None else list(chunks)
        self.counts = {chunk_id(c): Counter(tokenize(c["text_en"]) + tokenize(c["text_ar"])) for c in self.chunks}
        self.lengths = {cid: sum(counts.values()) for cid, counts in self.counts.items()}
        self.average = sum(self.lengths.values()) / len(self.chunks)
        self.seen_in = Counter(term for counts in self.counts.values() for term in counts)

    def score(self, query: str, chunk: dict[str, Any]) -> float:
        cid, total = chunk_id(chunk), 0.0
        for term in sorted(set(tokenize(query))):
            tf, n = self.counts[cid][term], self.seen_in[term]
            if tf:
                idf = math.log(1 + (len(self.chunks) - n + 0.5) / (n + 0.5))
                norm = 1 - BM25_B + BM25_B * self.lengths[cid] / self.average
                total += idf * tf * (BM25_K1 + 1) / (tf + BM25_K1 * norm)
        return total

    def __call__(self, query: str, documents: list[str], k: int) -> list[dict[str, Any]]:
        scored = [(self.score(query, c), c) for c in self.chunks if c["document_id"] in documents]
        ranked = sorted((pair for pair in scored if pair[0] > 0), key=lambda pair: (-pair[0], chunk_id(pair[1])))
        return [chunk for _, chunk in ranked[:k]]


def targets() -> dict[str, list[str]]:
    """Per key step, each must_cite entry mapped to its chunk, as "Key clauses shown" maps it: two rules on one chunk
    count twice."""
    chunks = {r["id"]: f"{r['document_id']}:{r['chunk']}" for r in data.load_rules()}
    return {f"{sid}-{step['n']}": [chunks[rule] for rule in step["must_cite"]]
            for sid in SCENARIOS for step in data.load_key(sid)["steps"] if step["must_cite"]}


def queries() -> list[dict[str, Any]]:
    """One query per key step and language: the text the step's agent receives, within its documents."""
    found = []
    for sid in SCENARIOS:
        steps = {s["n"]: s for s in data.load_scenario(sid)["steps"]}
        for step in data.load_key(sid)["steps"]:
            if step["must_cite"]:
                found += [{"step": f"{sid}-{step['n']}", "lang": lang, "text": steps[step["n"]][f"text_{lang}"],
                           "documents": AGENTS[step["agent"]].documents_of()} for lang in LANGS]
    return found


def _corpus() -> dict[str, dict[str, Any]]:
    """Chunk id to its id, its text as `kb ingest` embeds it, and its document."""
    return {chunk_id(c): {"text": (c["text_en"] + "\n" + c["text_ar"]).strip(), "document_id": c["document_id"]}
            for c in kb.iter_chunks()}


def inputs_hash() -> str:
    payload = {"queries": queries(), "corpus": {cid: c["text"] for cid, c in _corpus().items()}}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def context_corpus(variant: str, table: dict[str, Any] | None = None) -> dict[str, dict[str, Any]]:
    """Chunk id to the string a context variant embeds (and a reranker reads), and its document. `bge-m3` is the
    clause alone, as `_corpus()` has it."""
    if variant not in context.VARIANTS:
        return _corpus()
    table = table or context.load()
    return {chunk_id(c): {"text": context.embedded(c, variant, table), "document_id": c["document_id"]}
            for c in kb.iter_chunks()}


def context_hash(variant: str) -> str:
    texts = {cid: c["text"] for cid, c in context_corpus(variant).items()}
    return hashlib.sha256(json.dumps(texts, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def step_agents() -> dict[str, str]:
    """Per key step with a must_cite list, the agent the step goes to."""
    return {f"{sid}-{step['n']}": step["agent"]
            for sid in SCENARIOS for step in data.load_key(sid)["steps"] if step["must_cite"]}


@lru_cache(maxsize=None)
def mandate_of(agent: str) -> tuple[str, ...]:
    """The chunk ids the agent's mandate list puts in front of the model, as Agent.mandate_chunks gives them."""
    return tuple(chunk_id(c) for c in AGENTS[agent](None, None).mandate_chunks())


def english_only() -> set[str]:
    """Chunks with no Arabic text."""
    return {chunk_id(c) for c in kb.iter_chunks() if not c["text_ar"].strip()}


def pick(found: dict[str, int]) -> str:
    """Final order 6, part B, by rule: the most entries found in English and Arabic together; any name within 2 of
    the best that has fewer context parts wins (fewer parts, then more found, then the order of PICK_CANDIDATES)."""
    best = max(found.values())
    near = [name for name in PICK_CANDIDATES if name in found and found[name] >= best - 2]
    return min(near, key=lambda name: (context.context_parts(name), -found[name], PICK_CANDIDATES.index(name)))


def measure(retriever: Retriever) -> dict[str, dict[str, list[str]]]:
    lists: dict[str, dict[str, list[str]]] = {}
    for q in queries():
        hits = retriever(q["text"], q["documents"], K)
        lists.setdefault(q["step"], {})[q["lang"]] = [chunk_id(hit) for hit in hits]
    return lists


class StoredQueryRetriever(ChromaRetriever):
    """The bilingual index: the query's vector comes from the index's meta file, written when it was built."""

    def __init__(self, collection: Any, vectors: dict[str, list[float]]) -> None:
        super().__init__(collection)
        self.vectors = vectors

    def __call__(self, query: str, documents: list[str], k: int) -> list[dict[str, Any]]:
        where = {"document_id": {"$in": documents}} if len(documents) > 1 else {"document_id": documents[0]}
        result = self.collection.query(query_embeddings=[self.vectors[query]], n_results=k, where=where)
        return [kb.get_chunk(*hit.split(":", 1)) for hit in result["ids"][0]]


class EncodingRetriever(StoredQueryRetriever):
    """For a live run, which sends texts the index never stored: a stored query keeps its vector, any other is encoded
    once, by the model and revision the index was built with."""

    def __init__(self, collection: Any, vectors: dict[str, list[float]], encode: Callable[[str], list[float]]) -> None:
        super().__init__(collection, dict(vectors))
        self.encode = encode

    def __call__(self, query: str, documents: list[str], k: int) -> list[dict[str, Any]]:
        if query not in self.vectors:
            self.vectors[query] = self.encode(query)
        return super().__call__(query, documents, k)


def _collection(path: Path) -> Any | None:
    """kb_main in an index folder, or None; a missing folder stays missing."""
    if not path.exists():
        return None
    import chromadb
    from chromadb.errors import NotFoundError

    try:
        return chromadb.PersistentClient(path=str(path)).get_collection(COLLECTION)
    except NotFoundError:
        return None


def _require_current(collection: Any, name: str, fix: str, corpus: dict[str, dict[str, Any]] | None = None) -> None:
    """An index of other chunks would print a figure about the wrong corpus."""
    held = collection.get(include=["documents"])
    if dict(zip(held["ids"], held["documents"])) != {cid: c["text"] for cid, c in (corpus or _corpus()).items()}:
        raise StaleMeasurement(f"{name}: the index does not hold the chunks in kb/chunks; run `{fix}`")


def write_index(path: str | Path, name: str, revision: str, seconds: float, encode_passages: Encoder,
                encode_queries: Encoder, command: str = "",
                corpus: dict[str, dict[str, Any]] | None = None) -> None:
    """Embed every chunk and every query into a separate index. Nothing here touches data/chromadb. `corpus` is the
    embedded string per chunk (final order 6: a context variant); `_corpus()` when not given."""
    import chromadb

    path, corpus = Path(path), corpus or _corpus()
    texts = sorted({q["text"] for q in queries()})
    passages, vectors = encode_passages([c["text"] for c in corpus.values()]), encode_queries(texts)
    if path.exists():
        shutil.rmtree(path)
    client = chromadb.PersistentClient(path=str(path))
    collection = client.create_collection(COLLECTION, metadata={"hnsw:space": "cosine"}, embedding_function=None)
    collection.add(ids=list(corpus), embeddings=passages, documents=[c["text"] for c in corpus.values()],
                   metadatas=[{"document_id": c["document_id"]} for c in corpus.values()])
    meta = {"embedder": name, "revision": revision, "build_seconds": seconds, "command": command,
            "query_vectors": dict(zip(texts, vectors))}
    (path / META).write_text(json.dumps(meta, sort_keys=True, ensure_ascii=False), encoding="utf-8", newline="\n")


def load_record(path: str | Path = RECORD) -> dict[str, Any] | None:
    path = Path(path)
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def refresh(record_path: str | Path = RECORD, chroma_dir: str | Path = kb.CHROMA_DIR,
            bilingual_dir: str | Path = BILINGUAL_DIR) -> list[str]:
    """Re-measure each index on disk and write the record; an index that is not there leaves its lists as they are.
    Returns what happened, one line each."""
    record_path, lines = Path(record_path), []
    record = load_record(record_path) or {}
    shipped, bilingual = _collection(Path(chroma_dir)), _collection(Path(bilingual_dir))
    dense = {name: _collection(Path(bilingual_dir) / name) for name in DENSE}
    contexts = {name: _collection(Path(bilingual_dir) / name) for name in CONTEXT_VARIANTS}
    if shipped is None:
        lines.append(SHIPPED_NOT_BUILT)
    else:
        _require_current(shipped, SHIPPED, "uv run python -m onyx kb ingest")
        record["shipped"] = {"embedder": SHIPPED, "lists": measure(ChromaRetriever(shipped))}
    if bilingual is None:
        lines.append(NOT_BUILT)
    else:
        _require_current(bilingual, "bilingual", "retrieval-index")
        meta = json.loads((Path(bilingual_dir) / META).read_text(encoding="utf-8"))
        record["bilingual"] = {**{k: meta[k] for k in ("embedder", "revision", "build_seconds", "command")},
                               "lists": measure(StoredQueryRetriever(bilingual, meta["query_vectors"]))}
    if shipped is not None or bilingual is not None or any(c is not None for c in (*dense.values(), *contexts.values())):
        bm25 = BM25Retriever()
        record[BM25] = {"lists": measure(bm25)}
        for name, collection in dense.items():
            if collection is not None:
                _require_current(collection, name, f"retrieval-index --model {DENSE[name]}")
                meta = json.loads((Path(bilingual_dir) / name / META).read_text(encoding="utf-8"))
                stored = StoredQueryRetriever(collection, meta["query_vectors"])
                built = {k: meta[k] for k in ("embedder", "revision", "build_seconds", "command")}
                record[name] = {**built, "lists": measure(stored)}
                record[f"hybrid-{name}"] = {**built, "lists": measure(HybridRetriever(bm25, stored))}
        for name, collection in contexts.items():  # final order 6
            if collection is not None:
                corpus = context_corpus(name)
                _require_current(collection, name, f"retrieval-index --model {CONTEXT_MODEL} --context {name}", corpus)
                meta = json.loads((Path(bilingual_dir) / name / META).read_text(encoding="utf-8"))
                stored = StoredQueryRetriever(collection, meta["query_vectors"])
                built = {**{k: meta[k] for k in ("embedder", "revision", "build_seconds", "command")},
                         "context_sha256": context_hash(name)}
                record[name] = {**built, "lists": measure(stored)}
                record[f"hybrid-{name}"] = {**built, "lists": measure(HybridRetriever(bm25, stored))}
        record.update(inputs_sha256=inputs_hash(), k=K)
        record_path.write_text(json.dumps(record, indent=1, sort_keys=True, ensure_ascii=False) + "\n",
                               encoding="utf-8", newline="\n")
    return lines


def _download(name: str, revision: str | None = None) -> tuple[Path, str]:
    """Only what sentence-transformers loads, at one exact commit (these repos also hold other weight formats and
    hundreds of benchmark result files). The folder is named by the commit, so the revision printed is the one
    embedded with."""
    from huggingface_hub import list_repo_files, snapshot_download

    files = list_repo_files(name, revision=revision)
    weights = "model.safetensors" if "model.safetensors" in files else "pytorch_model.bin"
    path = Path(snapshot_download(name, revision=revision, allow_patterns=[weights, "*.json", "*.model", "*.txt"]))
    return path, path.name


def index_dir(name: str) -> Path:
    """e5-small keeps kb/index-bilingual/; each further model has its own sub-folder, so building one cannot move the
    e5-small section."""
    return next((BILINGUAL_DIR / short for short, full in DENSE.items() if full == name), BILINGUAL_DIR)


def build_bilingual(out: str | Path | None = None, models: list[str] | None = None) -> int:
    """The first model of the order's list that loads and embeds the whole corpus inside the limit is the one."""
    from sentence_transformers import SentenceTransformer

    corpus = [c["text"] for c in _corpus().values()]
    texts = sorted({q["text"] for q in queries()})
    for name in models or list(MODELS):
        command = f"uv run --with sentence-transformers=={metadata.version('sentence-transformers')} " \
                  f"python -m onyx retrieval-index --model {name}"
        query_prefix, passage_prefix = MODELS[name]
        started = time.perf_counter()
        try:
            path, revision = _download(name)
            print(f"{name}: revision {revision}, loading", flush=True)
            encoder = SentenceTransformer(str(path))

            def encode(prefix: str, items: list[str]) -> list[list[float]]:
                return encoder.encode([prefix + t for t in items], batch_size=8, normalize_embeddings=True,
                                      show_progress_bar=False).tolist()
            passages = encode(passage_prefix, corpus)
            vectors = encode(query_prefix, texts)
        except Exception as error:  # the order: try the next name
            print(f"{name}: failed after {time.perf_counter() - started:.0f} s: {error}", flush=True)
            continue
        seconds = round(time.perf_counter() - started, 1)
        if seconds >= BUILD_LIMIT_SECONDS:
            print(f"{name}: {seconds} s, over the limit of {BUILD_LIMIT_SECONDS} s", flush=True)
            continue
        path = Path(out) if out else index_dir(name)
        write_index(path, name, revision, seconds, lambda _, v=passages: v, lambda _, v=vectors: v, command)
        print(f"{name}: {len(corpus)} chunks and {len(texts)} queries embedded in {seconds} s; index in {path}", flush=True)
        return 0
    print("no bilingual model loaded", file=sys.stderr)
    return 1


def _load_encoder(name: str, revision: str) -> Callable[[str, list[str]], list[list[float]]]:
    """A sentence-transformers encoder at one commit, encoding as build_bilingual does."""
    from sentence_transformers import SentenceTransformer

    encoder = SentenceTransformer(str(_download(name, revision)[0]))
    return lambda prefix, items: encoder.encode([prefix + t for t in items], batch_size=8, normalize_embeddings=True,
                                                show_progress_bar=False).tolist()


def build_context_index(variant: str, out: str | Path | None = None,
                        load: Callable[[str, str], Callable[[str, list[str]], list[list[float]]]] = _load_encoder) -> int:
    """Final order 6: bge-m3, at the revision the repo's bge-m3 index names, over a context variant's string. Each
    variant its own folder of kb/index-bilingual/. Prints one line when it ends."""
    record = load_record() or {}
    if "bge-m3" not in record:
        print("no bge-m3 section in eval/retrieval.json: its revision is the one to embed with", file=sys.stderr)
        return 1
    revision = record["bge-m3"]["revision"]
    corpus = context_corpus(variant)
    texts = sorted({q["text"] for q in queries()})
    query_prefix, passage_prefix = MODELS[CONTEXT_MODEL]
    started = time.perf_counter()
    encode = load(CONTEXT_MODEL, revision)
    passages = encode(passage_prefix, [c["text"] for c in corpus.values()])
    vectors = encode(query_prefix, texts)
    seconds = round(time.perf_counter() - started, 1)
    try:
        version = metadata.version("sentence-transformers")
    except metadata.PackageNotFoundError:
        version = "?"
    command = (f"uv run --with sentence-transformers=={version} python -m onyx retrieval-index "
               f"--model {CONTEXT_MODEL} --context {variant}")
    path = Path(out) if out else BILINGUAL_DIR / variant
    write_index(path, CONTEXT_MODEL, revision, seconds, lambda _: passages, lambda _: vectors, command, corpus)
    print(f"{variant}: {len(corpus)} chunks and {len(texts)} queries embedded in {seconds} s at {revision}; "
          f"index in {path}", flush=True)
    return 0


# --- final order 6, part C: the reranker, one try ---------------------------------------------------------------------

Scorer = Callable[[str, list[str]], list[float]]


def found_by(record: dict[str, Any]) -> dict[str, int]:
    """Per pick candidate in the record, the entries found in the top 8, English and Arabic together."""
    targets_ = targets()
    return {name: sum(c in record[name]["lists"][step][lang][:K] for step, chunks in targets_.items()
                      for c in chunks for lang in LANGS)
            for name in PICK_CANDIDATES if name in record}


def _found(lists: dict[str, dict[str, list[str]]], targets_: dict[str, list[str]], lang: str) -> int:
    return sum(c in lists[step][lang][:K] for step, chunks in targets_.items() for c in chunks)


def reranker_kept(record: dict[str, Any], targets_: dict[str, list[str]] | None = None) -> dict[str, dict[str, Any]]:
    """Final order 6, part C: a reranker row is kept only if recall@8 rises in English and in Arabic against the picked
    index alone and its median is KEEP_SECONDS or less."""
    if (reranker := record.get("reranker")) is None:
        return {}
    targets_ = targets_ or targets()
    base = record[reranker["index"]]["lists"]
    kept = {}
    for name in sorted(n for n in record if n.startswith(RERANK_PREFIXES)):
        rises = all(_found(record[name]["lists"], targets_, lang) > _found(base, targets_, lang) for lang in LANGS)
        median_ = reranker["seconds"][name]["median"]
        kept[name] = {"kept": rises and median_ <= KEEP_SECONDS, "rises": rises, "median": median_}
    return kept


def _rank(score: Scorer, query: str, cids: list[str], texts: dict[str, str]) -> list[str]:
    scores = score(query, [texts[c] for c in cids])
    return [c for _, c in sorted(zip(scores, cids), key=lambda pair: (-pair[0], pair[1]))][:K]


PARTIAL = BILINGUAL_DIR / "rerank-partial.json"  # git-ignored: the batch so far, written after each query


def rerank_measure(picked: str, collection: Any, encode: Callable[[str], list[float]], score: Scorer,
                   log: Callable[[str], None] = print, prefixes: tuple[str, ...] = RERANK_PREFIXES,
                   partial: str | Path | None = None) -> tuple[dict[str, dict[str, dict[str, list[str]]]],
                                                               dict[str, dict[str, float]]]:
    """Per query: the picked index alone (encode, then search the top 8) and each reranker row asked for (its top 30
    reranked to 8; the whole document scope reranked to 8). Returns the rows' lists and the seconds per query of the
    picked index and each row. With `partial`, the lists and seconds so far are written after each query, and a run
    that was stopped resumes from that file."""
    corpus = context_corpus(picked)
    texts = {cid: c["text"] for cid, c in corpus.items()}
    rows = [p + picked for p in prefixes]
    state: dict[str, Any] = {"index": picked, "rows": rows, "lists": {r: {} for r in rows},
                             "seconds": {n: {} for n in (picked, *rows)}}
    if partial is not None and Path(partial).exists():
        held = json.loads(Path(partial).read_text(encoding="utf-8"))
        if held["index"] == picked and held["rows"] == rows:
            state = held
    all_queries = queries()
    for n, q in enumerate(all_queries, 1):
        key = f"{q['step']} {q['lang']}"
        if key in state["seconds"][picked]:
            continue
        where = {"document_id": {"$in": q["documents"]}} if len(q["documents"]) > 1 else {
            "document_id": q["documents"][0]}

        def search(k: int) -> list[str]:
            return collection.query(query_embeddings=[encode(q["text"])], n_results=k, where=where)["ids"][0]
        started = time.perf_counter()
        search(K)
        took = {picked: time.perf_counter() - started}
        scope = sorted(cid for cid, c in corpus.items() if c["document_id"] in q["documents"])
        for prefix, row in zip(prefixes, rows):
            started = time.perf_counter()
            ranked = _rank(score, q["text"], search(RERANK_DEPTH) if prefix == "rerank30-" else scope, texts)
            took[row] = time.perf_counter() - started
            state["lists"][row].setdefault(q["step"], {})[q["lang"]] = ranked
        for name, value in took.items():
            state["seconds"][name][key] = value
        if partial is not None:
            Path(partial).write_text(json.dumps(state, sort_keys=True, ensure_ascii=False), encoding="utf-8")
        log(f"{n}/{len(all_queries)} {key}: " + ", ".join(f"{name} {value:.3f} s" for name, value in took.items()) +
            (f" ({len(scope)} pairs in scope)" if "rerankall-" in prefixes else ""))
    timing = {name: {"median": round(median(v.values()), 4), "slowest": round(max(v.values()), 4)}
              for name, v in state["seconds"].items()}
    return state["lists"], timing


def _process_mb() -> float:
    """The working set of this process, in MB."""
    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes

        class Counters(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                        *((f, ctypes.c_size_t) for f in ("PeakWorkingSetSize", "WorkingSetSize",
                                                          "QuotaPeakPagedPoolUsage", "QuotaPagedPoolUsage",
                                                          "QuotaPeakNonPagedPoolUsage", "QuotaNonPagedPoolUsage",
                                                          "PagefileUsage", "PeakPagefileUsage"))]
        counters = Counters()
        counters.cb = ctypes.sizeof(Counters)
        kernel32, psapi = ctypes.WinDLL("kernel32"), ctypes.WinDLL("psapi")
        kernel32.GetCurrentProcess.restype = wintypes.HANDLE
        psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD]
        if not psapi.GetProcessMemoryInfo(kernel32.GetCurrentProcess(), ctypes.byref(counters), counters.cb):
            raise OSError(ctypes.get_last_error())
        return counters.WorkingSetSize / 2**20
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


def _disk_mb(folder: Path) -> float:
    return sum(p.resolve().stat().st_size for p in folder.rglob("*") if p.is_file()) / 2**20


def _load_reranker(path: Path) -> Scorer:
    """As the model card has it (https://huggingface.co/BAAI/bge-reranker-v2-m3/raw/main/README.md, read 2026-11-20)."""
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(str(path))
    model = AutoModelForSequenceClassification.from_pretrained(str(path))
    model.eval()

    def score(query: str, passages: list[str]) -> list[float]:
        out: list[float] = []
        with torch.no_grad():
            for start in range(0, len(passages), 16):
                pairs = [[query, p] for p in passages[start:start + 16]]
                inputs = tokenizer(pairs, padding=True, truncation=True, return_tensors="pt",
                                   max_length=RERANK_MAX_TOKENS)
                out += model(**inputs, return_dict=True).logits.view(-1, ).float().tolist()
        return out
    return score


def rerank(record_path: str | Path = RECORD, bilingual_dir: str | Path = BILINGUAL_DIR,
           prefixes: tuple[str, ...] = RERANK_PREFIXES) -> int:
    """`retrieval-rerank`: the reranker on the picked index, one test pair first, then the batch, a line per query."""
    record_path = Path(record_path)
    record = load_record(record_path) or {}
    found = found_by(record)
    if not any(name in found for name in CONTEXT_VARIANTS):
        print("no context section in eval/retrieval.json: build the variants and run `eval` first", file=sys.stderr)
        return 1
    picked = pick(found)
    print(f"picked by rule: {picked} ({'; '.join(f'{n} {v}' for n, v in found.items())})", flush=True)
    folder = Path(bilingual_dir) / picked
    collection = _collection(folder)
    if collection is None:
        print(f"{picked}: index not built", file=sys.stderr)
        return 1
    _require_current(collection, picked, f"retrieval-index --model {CONTEXT_MODEL} --context {picked}",
                     context_corpus(picked))
    meta = json.loads((folder / META).read_text(encoding="utf-8"))
    started = time.perf_counter()
    print(f"{RERANKER}: downloading (limit 30 minutes)", flush=True)
    rerank_path, rerank_revision = _download(RERANKER)
    print(f"{RERANKER}: revision {rerank_revision}, in {time.perf_counter() - started:.0f} s", flush=True)
    started = time.perf_counter()
    encode_texts = _load_encoder(meta["embedder"], meta["revision"])
    load_encoder = round(time.perf_counter() - started, 1)
    started = time.perf_counter()
    score = _load_reranker(rerank_path)
    load_reranker = round(time.perf_counter() - started, 1)
    print(f"loaded: {meta['embedder']} {load_encoder} s, {RERANKER} {load_reranker} s", flush=True)
    first = queries()[0]
    target = targets()[first["step"]][0]
    test = score(first["text"], [context_corpus(picked)[target]["text"]])
    print(f"test pair ({first['step']} {first['lang']}, {target}): score {test[0]:.4f}", flush=True)
    if len(test) != 1 or not math.isfinite(test[0]):
        print("the test pair did not score: batch not run", file=sys.stderr)
        return 1
    lists, timing = rerank_measure(picked, collection, lambda text: encode_texts(MODELS[CONTEXT_MODEL][0], [text])[0],
                                   score, log=lambda line: print(line, flush=True), prefixes=prefixes,
                                   partial=Path(bilingual_dir) / PARTIAL.name)
    memory = round(_process_mb(), 1)
    disk = {meta["embedder"]: round(_disk_mb(_download(meta["embedder"], meta["revision"])[0]), 1),
            RERANKER: round(_disk_mb(rerank_path), 1)}
    sha = context_hash(picked)
    for name, by_step in lists.items():
        record[name] = {"index": picked, "context_sha256": sha, "lists": by_step}
    record["reranker"] = {"model": RERANKER, "revision": rerank_revision, "index": picked, "context_sha256": sha,
                          "load_seconds": {meta["embedder"]: load_encoder, RERANKER: load_reranker},
                          "memory_mb": memory, "disk_mb": disk, "seconds": timing,
                          "not_run": [p + picked for p in RERANK_PREFIXES if p not in prefixes],
                          "command": "uv run --with sentence-transformers==6.2.0 python -m onyx retrieval-rerank --rows "
                                     + " ".join(p.rstrip("-") for p in prefixes)}
    record_path.write_text(json.dumps(record, indent=1, sort_keys=True, ensure_ascii=False) + "\n",
                           encoding="utf-8", newline="\n")
    print(f"memory {memory} MB; disk {disk}; per query {timing}; written to {record_path}", flush=True)
    (Path(bilingual_dir) / PARTIAL.name).unlink(missing_ok=True)
    return 0


@lru_cache(maxsize=None)
def _query_model(name: str, revision: str) -> Any:
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError as error:
        raise RetrieverRefused("a hybrid encodes unseen queries: run with "
                               "`uv run --with sentence-transformers==6.2.0`; nothing written") from error
    return SentenceTransformer(str(_download(name, revision)[0]))


def _encode_query(name: str, revision: str, text: str) -> list[float]:
    """One query vector, as build_bilingual makes them. The model loads on the first unseen query, so a run without
    sentence-transformers stops in the cost plan's dry pass, before any model call."""
    return _query_model(name, revision).encode([MODELS[name][0] + text], normalize_embeddings=True,
                                               show_progress_bar=False).tolist()[0]


class RerankedRetriever:
    """Final order 6: the reranker over a dense index's top 30 (`depth` 30) or over the whole document scope (`depth`
    None), top k in the shipped shape. It reads the string the index embedded. In no scored run."""

    def __init__(self, dense: Retriever, texts: dict[str, str], score: Callable[[], Scorer],
                 depth: int | None) -> None:
        self.dense, self.texts, self.score, self.depth = dense, texts, score, depth

    def __call__(self, query: str, documents: list[str], k: int) -> list[dict[str, Any]]:
        if not documents:
            return []
        if self.depth is None:
            candidates = sorted(cid for cid in self.texts if cid.split(":", 1)[0] in documents)
        else:
            candidates = [chunk_id(hit) for hit in self.dense(query, documents, self.depth)]
        ranked = _rank(self.score(), query, candidates, self.texts)[:k]
        return [kb.get_chunk(*cid.split(":", 1)) for cid in ranked]


@lru_cache(maxsize=None)
def _reranker(revision: str) -> Scorer:
    try:
        import transformers  # noqa: F401
    except ImportError as error:
        raise RetrieverRefused("a reranker row needs transformers: run with "
                               "`uv run --with sentence-transformers==6.2.0`; nothing written") from error
    return _load_reranker(_download(RERANKER, revision)[0])


# --- final order 8: family completion ---------------------------------------------------------------------------------

FAMILY_PREFIX = "fam-"
FAMILY_CAP = 6  # Fable, final order 8 part A: a unit of more clauses is not a family
_DOTTED = re.compile(r"[0-9]+(?:\.[0-9]+)+")
_BRACKETED = re.compile(r"([0-9]+)\(.+\)")
_BARE = re.compile(r"[0-9]+")


def unit_of(clause: str, bracketed: set[str] | frozenset[str] = frozenset()) -> str | None:
    """Final order 8 part A, from the clause id alone: dotted with three or more numbers, the id without its last
    number; dotted with two, the id itself; a number with a bracket, the number before it; a bare number, that number
    when `bracketed` (the numbers this document has with a bracket) holds it; anything else, no unit."""
    if _DOTTED.fullmatch(clause):
        parts = clause.split(".")
        return ".".join(parts[:-1]) if len(parts) >= 3 else clause
    if match := _BRACKETED.fullmatch(clause):
        return match.group(1)
    if _BARE.fullmatch(clause) and clause in bracketed:
        return clause
    return None


def _units(chunks: list[dict[str, Any]]) -> dict[tuple[str, str], list[str]]:
    """(document, unit) to its clause ids, in file order."""
    bracketed: dict[str, set[str]] = {}
    for c in chunks:
        if match := _BRACKETED.fullmatch(c["clause"]):
            bracketed.setdefault(c["document_id"], set()).add(match.group(1))
    units: dict[tuple[str, str], list[str]] = {}
    for c in chunks:
        if (unit := unit_of(c["clause"], bracketed.get(c["document_id"], set()))) is not None:
            units.setdefault((c["document_id"], unit), []).append(chunk_id(c))
    return units


def family_of(chunks: list[dict[str, Any]] | None = None) -> dict[str, list[str]]:
    """Clause id to its family (every clause of its document and unit, file order, itself included), for each clause
    in a family of 2 to FAMILY_CAP."""
    chunks = list(kb.iter_chunks()) if chunks is None else list(chunks)
    return {cid: members for members in _units(chunks).values() if 2 <= len(members) <= FAMILY_CAP
            for cid in members}


def oversized_units(chunks: list[dict[str, Any]] | None = None) -> dict[tuple[str, str], list[str]]:
    """The units of more than FAMILY_CAP clauses: not families (the order: print them, stop and ask)."""
    chunks = list(kb.iter_chunks()) if chunks is None else list(chunks)
    return {key: members for key, members in _units(chunks).items() if len(members) > FAMILY_CAP}


class FamilyRetriever:
    """Final order 8 part B: the inner retriever's top k, unchanged and in its order, then each hit's family members
    not already in the list, in hit order, within the call's documents. No clause twice. In no scored run."""

    def __init__(self, inner: Retriever, chunks: list[dict[str, Any]] | None = None) -> None:
        chunks = list(kb.iter_chunks()) if chunks is None else list(chunks)
        self.inner, self.by_id, self.family = inner, {chunk_id(c): c for c in chunks}, family_of(chunks)

    def __call__(self, query: str, documents: list[str], k: int) -> list[dict[str, Any]]:
        hits = list(self.inner(query, documents, k))
        out, seen = list(hits), {chunk_id(h) for h in hits}
        for hit in hits:
            for member in self.family.get(chunk_id(hit), ()):
                if member not in seen and self.by_id[member]["document_id"] in documents:
                    seen.add(member)
                    out.append(self.by_id[member])
        return out


def shown_words(chunk: dict[str, Any], lang: str) -> int:
    """Words of a clause as the agent shows it, as final order 7 part 2 counted them: English text, plus the Arabic
    text for an Arabic query."""
    text = chunk["text_en"] + (" " + chunk["text_ar"] if lang == "ar" and chunk["text_ar"] else "")
    return len(text.split())


def _fix(short: str) -> str:
    if short in CONTEXT_VARIANTS:
        return f"retrieval-index --model {CONTEXT_MODEL} --context {short}"
    return f"retrieval-index --model {DENSE[short]}"


def _dense_live(short: str, bilingual_dir: Path, encode_query: Callable[[str, str, str], list[float]],
                name: str) -> EncodingRetriever:
    folder = bilingual_dir / short
    collection = _collection(folder)
    if collection is None:
        raise RetrieverRefused(f"{name}: index not built; run `{_fix(short)}`; nothing written")
    _require_current(collection, short, _fix(short), context_corpus(short))
    meta = json.loads((folder / META).read_text(encoding="utf-8"))
    return EncodingRetriever(collection, meta["query_vectors"],
                             lambda text: encode_query(meta["embedder"], meta["revision"], text))


def named_retriever(name: str, bilingual_dir: str | Path = BILINGUAL_DIR,
                    encode_query: Callable[[str, str, str], list[float]] = _encode_query,
                    reranker: Callable[[str], Scorer] = _reranker) -> Retriever:
    """A `record --retriever` name, built, refused when its index is missing or holds other chunks: `hybrid-<x>` is
    the fusion of bm25 and that dense index; a context name or `bge-m3` is that dense index alone (final order 6);
    `rerank30-<x>` and `rerankall-<x>` are the reranker on it, at the revision the record measured. A query the index
    never stored is encoded live. `retrieval="kb_main"` stays true: each index folder holds a collection of that name."""
    bilingual_dir = Path(bilingual_dir)
    if name.startswith(FAMILY_PREFIX):  # final order 8: family completion on that dense index
        short = name.removeprefix(FAMILY_PREFIX)
        return FamilyRetriever(_dense_live(short, bilingual_dir, encode_query, name))
    if name.startswith("hybrid-"):
        return HybridRetriever(BM25Retriever(), _dense_live(name.removeprefix("hybrid-"), bilingual_dir,
                                                            encode_query, name))
    for prefix in RERANK_PREFIXES:
        if name.startswith(prefix):
            short = name.removeprefix(prefix)
            measured = (load_record() or {}).get("reranker")
            if measured is None or measured["index"] != short:
                raise RetrieverRefused(f"{name}: no reranker measured on {short}; run `retrieval-rerank`; "
                                       "nothing written")
            dense = _dense_live(short, bilingual_dir, encode_query, name)
            texts = {cid: c["text"] for cid, c in context_corpus(short).items()}
            return RerankedRetriever(dense, texts, lambda: reranker(measured["revision"]),
                                     RERANK_DEPTH if prefix == "rerank30-" else None)
    return _dense_live(name, bilingual_dir, encode_query, name)


# --- final order 6, part D: the held-out command ----------------------------------------------------------------------

def heldout_names(record: dict[str, Any]) -> list[str]:
    """shipped, bge-m3, the picked index, and each reranker row part C kept."""
    picked = pick(found_by(record))
    kept = [name for name, row in reranker_kept(record).items() if row["kept"]]
    return list(dict.fromkeys(("shipped", "bge-m3", picked, *kept)))


def _heldout_row(retriever: Retriever, entries: list[dict[str, Any]], k: int,
                 log: Callable[[str], None], name: str) -> dict[str, Any]:
    """One retriever over the file at k. recall_at_8: targets in the top 8 (final order 6). Final order 8: found,
    targets anywhere in the list it returns; handed, found or in the entry's agent's mandate list; length, clauses and
    words (shown_words) per query."""
    lists, counts = {}, {what: {lang: {"hits": 0, "n": 0} for lang in LANGS}
                         for what in ("recall_at_8", "found", "handed")}
    sizes: dict[str, list[tuple[int, int]]] = {lang: [] for lang in LANGS}
    for n, e in enumerate(entries, 1):
        hits = retriever(e["text"], AGENTS[e["agent"]].documents_of(), k)
        ranked = [chunk_id(h) for h in hits]
        lists[e["id"]] = ranked
        mandate = set(mandate_of(e["agent"]))
        for t in e["targets"]:
            for what, hit in (("recall_at_8", t in ranked[:K]), ("found", t in ranked),
                              ("handed", t in ranked or t in mandate)):
                counts[what][e["lang"]]["hits"] += hit
                counts[what][e["lang"]]["n"] += 1
        sizes[e["lang"]].append((len(hits), sum(shown_words(h, e["lang"]) for h in hits)))
        log(f"{name} {n}/{len(entries)} {e['id']} {e['lang']}: {len(hits)} clauses, "
            f"{sum(t in ranked for t in e['targets'])} of {len(e['targets'])} found")
    length = {lang: {"clauses_mean": round(sum(s[0] for s in v) / len(v), 2), "clauses_max": max(s[0] for s in v),
                     "words_mean": round(sum(s[1] for s in v) / len(v), 1), "words_max": max(s[1] for s in v)}
              for lang, v in sizes.items() if v}
    words = {e["id"]: sum(shown_words(kb.get_chunk(*c.split(":", 1)), e["lang"]) for c in lists[e["id"]])
             for e in entries}
    return {**counts, "k": k, "length": length, "words": words, "lists": lists}


def heldout(path: str | Path, retrievers: dict[str, Retriever], out: str | Path = HELDOUT,
            log: Callable[[str], None] = print, same_length: tuple[str, str] | None = None) -> dict[str, Any]:
    """Recall@8 per language of each retriever on a file of {id, lang, text, agent, targets}. Writes `out`, never the
    123-entry record. Final order 8: with `same_length` (inner, family), the inner retriever is asked once more at
    k = 8 + m, m the mean clauses the family row adds per query on this file, rounded up."""
    path, out = Path(path), Path(out)
    if out.resolve() == RECORD.resolve():
        raise ValueError("the held-out figures never go into eval/retrieval.json")
    raw = path.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    log(f"{path.name}: sha256 {sha}")
    entries = json.loads(raw.decode("utf-8"))
    known = {chunk_id(c) for c in kb.iter_chunks()}
    for e in entries:
        unknown = [t for t in e["targets"] if t not in known]
        if e["lang"] not in LANGS or e["agent"] not in AGENTS or unknown:
            raise ValueError(f"{e['id']}: lang, agent or targets not known ({', '.join(unknown)})")
    result: dict[str, Any] = {"queries_sha256": sha, "file": path.name, "k": K, "entries": len(entries), "names": {}}
    def run(name: str, retriever: Retriever, k: int) -> None:
        row = _heldout_row(retriever, entries, k, log, name)
        result["names"][name] = row
        log(f"{name} (k {k}): found " + "; ".join(
            f"{lang} {c['hits']} of {c['n']}" + (f" ({c['hits'] / c['n']:.2f})" if c["n"] else "")
            for lang, c in row["found"].items()))
    for name, retriever in retrievers.items():
        run(name, retriever, K)
    if same_length and all(n in result["names"] for n in same_length):
        inner, family = (result["names"][n]["lists"] for n in same_length)
        added = [len(family[i]) - len(inner[i]) for i in inner]
        m = math.ceil(sum(added) / len(added)) if added else 0
        name = f"{same_length[0]}@{K + m}"
        result["same_length"] = {"of": same_length[1], "mean_added": round(sum(added) / len(added), 3) if added else 0,
                                 "m": m, "k": K + m, "name": name}
        run(name, retrievers[same_length[0]], K + m)
    out.write_text(json.dumps(result, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8",
                   newline="\n")
    log(f"written to {out}")
    return result


def _heldout_cli(args) -> int:
    record = load_record() or {}
    names = heldout_names(record)
    picked = pick(found_by(record))
    names.append(FAMILY_PREFIX + picked)  # final order 8: the pick with family completion, then the same-length row
    try:
        shipped = _collection(kb.CHROMA_DIR)
        if shipped is None:
            raise RetrieverRefused("shipped index not built; run `kb ingest`")
        built = {name: ChromaRetriever(shipped) if name == "shipped" else named_retriever(name) for name in names}
    except RetrieverRefused as error:
        print(f"stopped: {error}")
        return 2
    heldout(args.queries, built, same_length=(picked, FAMILY_PREFIX + picked))
    return 0


def _cli(args) -> int:
    if args.context:
        if args.model != CONTEXT_MODEL:
            print(f"--context takes --model {CONTEXT_MODEL}", file=sys.stderr)
            return 2
        return build_context_index(args.context)
    return build_bilingual(models=[args.model] if args.model else None)


def register(subparsers) -> None:
    parser = subparsers.add_parser("retrieval-index", help="build the bilingual index the retrieval benchmark reads "
                                   "(kb/index-bilingual, git-ignored; needs `uv run --with sentence-transformers`)")
    parser.add_argument("--model", choices=list(MODELS), help="one model instead of the order's list")
    parser.add_argument("--context", choices=CONTEXT_VARIANTS,
                        help="final order 6: bge-m3 over the clause with this context in front (kb/context.json)")
    parser.set_defaults(func=_cli)
    rerank_parser = subparsers.add_parser("retrieval-rerank", help=f"final order 6: {RERANKER} on the picked index, "
                                          "its top 30 and the whole document scope, timed (needs `uv run --with "
                                          "sentence-transformers`)")
    rerank_parser.add_argument("--rows", nargs="+", choices=[p.rstrip("-") for p in RERANK_PREFIXES],
                               default=[p.rstrip("-") for p in RERANK_PREFIXES], help="the reranker rows to measure")
    rerank_parser.set_defaults(func=lambda args: rerank(prefixes=tuple(f"{r}-" for r in args.rows)))
    heldout_parser = subparsers.add_parser("retrieval-heldout", help="final order 6: recall@8 of shipped, bge-m3, the "
                                           "picked index and a kept reranker row on a held-out file; writes "
                                           "eval/retrieval-heldout.json")
    heldout_parser.add_argument("--queries", required=True, help="a JSON list of {id, lang, text, agent, targets}")
    heldout_parser.set_defaults(func=_heldout_cli)
