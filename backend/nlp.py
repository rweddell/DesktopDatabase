import spacy
from typing import List, Tuple

nlp = spacy.load("en_core_web_sm")

ENTITY_TYPES = {"PERSON", "ORG", "GPE", "LOC", "PRODUCT", "EVENT", "FAC", "WORK_OF_ART"}


def _find_entity_for_token(token, doc):
    """Return (text, type) if the token falls within a named entity, else None."""
    for ent in doc.ents:
        if ent.start <= token.i < ent.end and ent.label_ in ENTITY_TYPES:
            return ent.text, ent.label_
    for chunk in doc.noun_chunks:
        if chunk.start <= token.i < chunk.end:
            return chunk.text, "CONCEPT"
    return token.text, "CONCEPT"


def extract_entities_and_relations(
    text: str,
) -> Tuple[
    List[Tuple[str, str, str, str, str]],  # (subj_text, subj_type, rel, obj_text, obj_type)
    List[Tuple[str, str]],                 # standalone (text, type)
]:
    doc = nlp(text)
    relations: List[Tuple[str, str, str, str, str]] = []

    for sent in doc.sents:
        root = next(
            (t for t in sent if t.dep_ == "ROOT" and t.pos_ == "VERB"), None
        )

        if root is None:
            ents = [e for e in doc.ents if e.start >= sent.start and e.end <= sent.end and e.label_ in ENTITY_TYPES]
            for i in range(len(ents) - 1):
                relations.append((ents[i].text, ents[i].label_, "related_to", ents[i + 1].text, ents[i + 1].label_))
            continue

        subjects = [t for t in sent if t.dep_ in ("nsubj", "nsubjpass") and t.head == root]
        objects = [
            t for t in sent
            if t.dep_ in ("dobj", "pobj", "attr", "appos")
            and (t.head == root or t.head.head == root)
        ]

        relation = root.lemma_

        for subj in subjects:
            subj_text, subj_type = _find_entity_for_token(subj, doc)
            for obj in objects:
                obj_text, obj_type = _find_entity_for_token(obj, doc)
                if subj_text.strip() and obj_text.strip() and subj_text.lower() != obj_text.lower():
                    relations.append((subj_text, subj_type, relation, obj_text, obj_type))

    mentioned = {t for r in relations for t in (r[0].lower(), r[3].lower())}
    standalone = [
        (e.text, e.label_)
        for e in doc.ents
        if e.label_ in ENTITY_TYPES and e.text.lower() not in mentioned
    ]

    return relations, standalone
