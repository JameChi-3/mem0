"""Runnable examples for mem0.utils.lemmatization.

Run from the repository root:

    .venv/bin/python samples/lemmatization_sample.py
"""

from collections.abc import Callable
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def check_basic_lemmatization(result: str) -> None:
    require("cat" in result, "expected 'cat' in the result")
    require("run" in result or "running" in result, "expected a form of 'run' in the result")
    require("the" not in result.split(), "expected the stop word 'the' to be removed")


def check_verb_forms_normalized(result: str) -> None:
    require("attend" in result or "attended" in result, "expected a form of 'attend' in the result")
    require("meeting" in result, "expected the -ing form 'meeting' to be preserved")


def check_ing_preservation(result: str) -> None:
    tokens = result.split()
    require("attending" in tokens or "attend" in tokens, "expected 'attending' or 'attend' in the result")


def check_empty_string(result: str) -> None:
    require(result == "", "expected an empty result for empty input")


def check_punctuation_removed(result: str) -> None:
    require("," not in result, "expected commas to be removed")
    require("!" not in result, "expected exclamation marks to be removed")
    require("?" not in result, "expected question marks to be removed")


def check_lowercased(result: str) -> None:
    require(all(token == token.lower() for token in result.split()), "expected all tokens to be lowercase")


def check_stop_words_removed(result: str) -> None:
    tokens = result.split()
    stop_words = ["this", "is", "a", "very", "of", "the"]
    require(all(stop_word not in tokens for stop_word in stop_words), "expected all stop words to be removed")


CHECKS: list[tuple[str, str, Callable[[str], None]]] = [
    ("Basic lemmatization", "The cats are running quickly", check_basic_lemmatization),
    ("Verb forms normalized", "she attended multiple meetings yesterday", check_verb_forms_normalized),
    ("-ing preservation", "attending the morning meeting", check_ing_preservation),
    ("Empty string", "", check_empty_string),
    ("Punctuation removed", "Hello, world! How are you?", check_punctuation_removed),
    ("Lowercased", "PYTHON Programming LANGUAGE", check_lowercased),
    ("Stop words removed", "this is a very simple test of the system", check_stop_words_removed),
]


def ensure_spacy_model() -> None:
    try:
        import spacy
    except ImportError as exc:
        raise SystemExit(
            "spaCy is not installed. Install the NLP extra with: pip install 'mem0ai[nlp]'"
        ) from exc

    if not spacy.util.is_package("en_core_web_sm"):
        raise SystemExit(
            "The spaCy model en_core_web_sm is not installed. "
            "Install it with: python -m spacy download en_core_web_sm"
        )


def main() -> None:
    from mem0.utils.lemmatization import lemmatize_for_bm25

    ensure_spacy_model()

    passed = 0
    for label, text, check in CHECKS:
        result = lemmatize_for_bm25(text)
        check(result)
        passed += 1
        print(f"\n[{label}]")
        print(f"  Input:  {text or '(empty string)'}")
        print(f"  Output: {result or '(empty string)'}")

    print(f"\n{passed}/{len(CHECKS)} checks passed")


if __name__ == "__main__":
    main()
