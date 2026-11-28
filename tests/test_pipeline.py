"""Unit tests for each step of the RAG pipeline."""
import json
from pathlib import Path

import pytest

from secrag.answer import Assistant, check_citations, cited_numbers
from secrag.bm25 import BM25
from secrag.chunker import chunk_file, load_knowledge_base, slugify, split_words
from secrag.embed import TfidfEmbedder, cosine
from secrag.generate import REFUSAL, ExtractiveGenerator, build_prompt
from secrag.retrieve import Hit, retrieve, rrf
from secrag.text import stem, tokenize

KB = Path(__file__).parent.parent / "knowledge_base"


@pytest.fixture(scope="module")
def assistant():
    return Assistant(knowledge_base=KB)


# --- Step 1-2: text and chunking -------------------------------------------------

def test_tokenize_keeps_security_codes_whole():
    assert {"4624", "t1110", "t1071.004", "5.26"} <= set(tokenize("4624 T1110 T1071.004 control 5.26"))


def test_stemming_matches_word_forms():
    assert stem("logged") == stem("logging") == stem("logs") == "log"


def test_chunks_split_at_headings_with_metadata():
    chunks = chunk_file(KB / "iso27001-control-map.md")
    c = next(c for c in chunks if c.id == "iso:5.26")
    assert c.section.startswith("5.26") and c.framework.startswith("ISO") and "procedures" in c.text


def test_every_chunk_id_is_unique():
    ids = [c.id for c in load_knowledge_base(KB)]
    assert len(ids) == len(set(ids))


def test_long_sections_split_with_overlap():
    words = " ".join(f"w{i}" for i in range(500))
    parts = split_words(words, max_words=220, overlap=30)
    assert len(parts) == 3
    assert parts[0].split()[-30:] == parts[1].split()[:30]     # overlap carries over


def test_slug_uses_code_when_heading_starts_with_one():
    assert slugify("T1110 Brute Force") == "t1110"
    assert slugify("Brute force: successful logon") == "brute-force-successful-logon"


# --- Step 3: search --------------------------------------------------------------

def test_bm25_ranks_exact_code_first():
    docs = ["failed logon events", "event 4624 is a successful logon", "firewall rules"]
    assert BM25(docs).search("4624")[0][0] == 1


def test_cosine_similarity():
    assert cosine({"a": 1.0}, {"a": 2.0}) == pytest.approx(1.0)
    assert cosine({"a": 1.0}, {"b": 1.0}) == 0.0
    q, a = [0.8, 0.2, 0.1], [0.9, 0.1, 0.1]                    # the toy example from the docs
    assert cosine(q, a) == pytest.approx(0.99, abs=0.01)


def test_rrf_rewards_agreement():
    # chunk 2 is 2nd by keyword and 1st by vector: 1/62 + 1/61 = 0.0325
    scores = rrf([[5, 2], [2, 9, 5]])
    assert scores[2] == pytest.approx(1 / 62 + 1 / 61)
    assert max(scores, key=scores.get) == 2


def test_metadata_filter_only_returns_iso_controls(assistant):
    hits = retrieve(assistant.index, "respond to an incident", only=lambda c: c.framework.startswith("ISO"))
    assert hits and all(h.chunk.id.startswith("iso:") for h in hits)


# --- Step 4-5: answers and safety checks -----------------------------------------

def test_answer_cites_and_maps_controls(assistant):
    a = assistant.ask("What should we do after a brute force attack where the attacker logged in successfully?")
    assert not a.refused and not a.warnings
    assert "disable" in a.text.lower() and "[1]" in a.text
    assert a.related_controls


def test_refuses_question_not_in_knowledge_base(assistant):
    a = assistant.ask("What is our annual cybersecurity budget?")
    assert a.refused and a.text == REFUSAL


def test_citation_check_flags_made_up_source():
    assert check_citations("Disable the account [1] and reset it [6].", 4) == [
        "cites sources that were not retrieved: [6]"]


def test_citation_check_flags_missing_citations():
    assert check_citations("Disable the account.", 4) == ["answer has no citations"]


def test_cited_numbers_handles_grouped_citations():
    assert cited_numbers("a [1] b [2, 3]") == {1, 2, 3}


def test_extractive_generator_only_uses_given_chunks(assistant):
    hits = retrieve(assistant.index, "How do I respond to a port scan from the internet?")
    text = ExtractiveGenerator(assistant.index.bm25.idf).generate("port scan internet", hits)
    assert cited_numbers(text) <= set(range(1, len(hits) + 1))


def test_prompt_numbers_every_source(assistant):
    hits = retrieve(assistant.index, "phishing email")
    prompt = build_prompt("phishing email", hits)
    assert all(f"[{n}]" in prompt for n in range(1, len(hits) + 1))


def test_eval_questions_reference_real_chunks():
    ids = {c.id for c in load_knowledge_base(KB)}
    questions = json.loads((Path(__file__).parent.parent / "evals" / "questions.json").read_text())
    for q in questions:
        assert set(q["expected"]) <= ids, q["id"]
