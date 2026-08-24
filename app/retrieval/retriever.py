import math
import re
from collections import Counter
from app.models import RetrievalResult

STOP = {
    "the","a","an","is","are","do","does","can","i","my","what","how","when","where",
    "and","or","to","of","for","in","on","it","this","that","with","have","has","your",
    "you","me","be","will","about","all","please","did","does","was","were","would"
}

SYNONYMS = {
    "returning":"return", "returned":"return", "returns":"return",
    "backpack":"bag", "backpacks":"bag", "weekender":"bag",
    "ship":"shipping", "ships":"shipping", "country":"international",
    "arrive":"delivery", "arrival":"delivery", "arriving":"delivery",
    "broken":"damaged", "defective":"damaged", "wrong":"incorrect",
    "cleaning":"clean", "dishwasher":"dishwasher", "dish":"dishwasher",
    "cancelled":"cancel", "canceled":"cancel",
}

def tokenize(text):
    terms = []
    for word in re.findall(r"[a-z0-9]+", text.lower()):
        if word in STOP:
            continue
        terms.append(word)
        if word in SYNONYMS:
            terms.append(SYNONYMS[word])
    return terms

class Retriever:
    def __init__(self, chunks):
        self.chunks = chunks
        self.docs = [tokenize(c.text + " " + c.heading + " " + c.title) for c in chunks]
        self.df = Counter()
        for terms in self.docs:
            for t in set(terms):
                self.df[t] += 1
        self.n = max(1, len(self.docs))

    def score(self, query, idx):
        q = tokenize(query)
        terms = self.docs[idx]
        counts = Counter(terms)
        score = 0.0
        for t in q:
            if t in counts:
                idf = math.log((1+self.n)/(1+self.df[t])) + 1
                score += (1 + math.log(counts[t])) * idf
        # Normalize by document length.
        return score / math.sqrt(max(1, len(set(terms))))

    def authority(self, chunk):
        m = chunk.metadata
        if m.get("customer_answering") is False or m.get("audience") == "internal":
            return -100
        bonus = 0
        if m.get("status") == "active": bonus += 1.2
        if m.get("status") == "superseded": bonus -= 2.5
        if m.get("status") == "draft": bonus -= 3
        if m.get("policy_authority") == "official": bonus += .7
        if m.get("audience") == "customer": bonus += .2
        return bonus

    def search(self, query, k=8):
        scored = []
        for i, chunk in enumerate(self.chunks):
            base = self.score(query, i)
            if base <= 0:
                continue
            scored.append(RetrievalResult(chunk, base + self.authority(chunk)))
        scored.sort(key=lambda x: x.score, reverse=True)
        return scored[:k]
