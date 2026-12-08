"""Runnable examples for mem0.utils.entity_extraction.

Run from the repository root:

    .venv/bin/python samples/entity_extraction_sample.py
"""

from mem0.utils.entity_extraction import extract_entities, extract_entities_batch


SINGLE_TEXT_EXAMPLES = [
    (
        "Proper nouns and topics",
        "John Smith works at Google on machine learning projects.",
    ),
    (
        "Quoted titles",
        'She is reading "The Great Gatsby" this week.',
    ),
    (
        "Technical identifiers",
        "The email field for Mem0 lives at person.properties.email.",
    ),
    (
        "Deduplication",
        "Google is great. I love working at Google.",
    ),
    (
        "Empty input",
        "",
    ),
]

BATCH_TEXTS = [
    "John works at Google.",
    "Mary lives in Paris.",
    "The cat sat on the mat.",
]


def print_entities(entities: list[tuple[str, str]]) -> None:
    if not entities:
        print("  (no entities)")
        return

    for entity_type, entity_text in entities:
        print(f"  {entity_type:<10} {entity_text}")


def main() -> None:
    print("Single-text entity extraction")
    for label, text in SINGLE_TEXT_EXAMPLES:
        entities = extract_entities(text)
        print(f"\n[{label}]")
        print(f"  Input: {text or '(empty string)'}")
        print_entities(entities)

    print("\nBatch entity extraction")
    batch_results = extract_entities_batch(BATCH_TEXTS)
    for index, (text, entities) in enumerate(zip(BATCH_TEXTS, batch_results, strict=True), start=1):
        print(f"\n[{index}] {text}")
        print_entities(entities)


if __name__ == "__main__":
    main()
