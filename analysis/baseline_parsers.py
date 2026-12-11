"""Classical baselines used in the 2026 QRAG runs, copied verbatim from
qrag_1200_on_simulator8.ipynb (main branch, PART 2). Only this docstring and the
import lines are new.

What each baseline actually sees:
- SpacyParser: the sentence plus both candidate strings. It counts how many lemmas
  of the sentence's nsubj/ROOT/dobj/pobj tokens appear inside each candidate;
  ties go to `truth`. This is a word-overlap heuristic, not a parser evaluation.
- AgenticParser: the *question* and each candidate phrase, but NOT the sentence.
  It picks the candidate the cross-encoder rates more relevant to the question,
  so it cannot use the sentence's syntax at all.
"""
import spacy
from sentence_transformers import CrossEncoder


class SpacyParser:
    def __init__(self):
        self.nlp = spacy.load("en_core_web_sm")
        
    def parse(self, sentence, truth, conflict):
        doc = self.nlp(sentence)
        extracted_core = []
        for token in doc:
            if token.dep_ in ("nsubj", "ROOT", "dobj", "pobj"):
                extracted_core.append(token.lemma_.lower())
                
        core_str = " ".join(extracted_core)
        truth_overlap = sum(1 for word in core_str.split() if word in truth.lower())
        conflict_overlap = sum(1 for word in core_str.split() if word in conflict.lower())
        return 1 if truth_overlap >= conflict_overlap else 0

class AgenticParser:
    def __init__(self):
        print("Loading BAAI/bge-reranker-v2-m3 Cross-Encoder...")
        self.reranker = CrossEncoder('BAAI/bge-reranker-v2-m3')

    def parse(self, query, truth, conflict):
        scores = self.reranker.predict([(query, truth), (query, conflict)])
        return 1 if scores[0] > scores[1] else 0
