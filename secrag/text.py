"""Small text helpers shared by every part of the pipeline."""
import re

# Words so common they say nothing about what a question is about.
STOPWORDS = set("""
a an the and or but if of to in on at by for from with without as is are was were be been being
it its this that these those there their they them we our us you your i me my he she his her
what which who whom whose when where why how do does did done can could should would will shall
may might must have has had not no yes so than then too very just also into out up down over under
about after before again any all each both few more most other some such only own same s t
""".split())

TOKEN_RE = re.compile(r"[a-z0-9]+(?:\.[a-z0-9]+)*")


def stem(word):
    """Very light stemming so "logged", "logs" and "logging" all match "log".

    Deliberately crude: it only needs to be consistent, because questions and
    chunks go through exactly the same function.
    """
    if len(word) <= 3 or not word.isalpha():
        return word
    for suffix, repl in (("ies", "y"), ("ing", ""), ("ed", ""), ("es", ""), ("s", "")):
        if word.endswith(suffix) and not word.endswith("ss"):
            word = word[: -len(suffix)] + repl
            break
    if len(word) > 3 and word[-1] == word[-2] and word[-1] not in "aeiouls":
        word = word[:-1]                                  # logg -> log
    if len(word) > 4 and word.endswith("e"):
        word = word[:-1]                                  # force -> forc, forced -> forc
    return word


def tokenize(text):
    """Lowercase, drop filler words, lightly stem. Codes like 4624, t1110 and 5.26 stay whole."""
    return [stem(t) for t in TOKEN_RE.findall(text.lower()) if t not in STOPWORDS]


def sentences(text):
    """Split text into sentences."""
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p.strip() for p in parts if p.strip()]
