"""Inflection (jalgau) and case detection for Kazakh nouns.

Two public functions:

* :func:`jalgau` adds a plural (көптік) and/or case (септік) suffix to a word.
* :func:`get_jalgau` detects the case of an inflected word and can optionally
  apply that same case to another word.
"""

from __future__ import annotations

from enum import IntEnum
from typing import Callable, Dict, NamedTuple, Optional, TypedDict, Union, overload

__all__ = ["Septik", "SeptikInfo", "SEPTIK_NAMES", "jalgau", "get_jalgau"]


# Character sets ------------------------------------------------------------

VOWELS_HARD = frozenset("аоұыя")
VOWELS_SOFT = frozenset("әеиөүіэю")
CONSONANTS_HARD = frozenset("кқпстфхһчцшщбвгдъ")
CONSONANTS_SOFT = frozenset("жз")

CASE1_SET_A = frozenset("аоыәеөіэмнңяё")
CASE1_SET_B = frozenset("июлрйжзьуүұ")
CASE2_SET_A = frozenset("аоуұыәеиөүіэйлрмнңжзяьёю")
CASE3_SET_A = frozenset("июйлрмнңужзь")
CASE3_SET_B = frozenset("аоуұыәеиөүіэяё")
CASE4_SET_A = frozenset("аоуұыәеиөүіэйлрмнңужзяьюё")
CASE5_SET_A = frozenset("аоуұыәеиөүіэйлржзяьюё")
CASE5_SET_B = frozenset("мнң")

_HARD = 1  # жуан
_SOFT = 2  # жіңішке


class Septik(IntEnum):
    """The seven Kazakh grammatical cases."""

    ATAU = 0  # Атау (nominative)
    ILIK = 1  # Ілік (genitive)
    BARYS = 2  # Барыс (dative)
    TABYS = 3  # Табыс (accusative)
    JATYS = 4  # Жатыс (locative)
    SHYGYS = 5  # Шығыс (ablative)
    KOMEKTES = 6  # Көмектес (instrumental)


SEPTIK_MAP: Dict[str, int] = {"a": 0, "i": 1, "b": 2, "t": 3, "j": 4, "sh": 5, "k": 6}


class SeptikInfo(TypedDict):
    septik: str
    latin: str
    key: str
    code: int


SEPTIK_NAMES: Dict[int, Dict[str, str]] = {
    0: {"cyrillic": "Атау", "latin": "Atau", "key": "a"},
    1: {"cyrillic": "Ілік", "latin": "Ilik", "key": "i"},
    2: {"cyrillic": "Барыс", "latin": "Barys", "key": "b"},
    3: {"cyrillic": "Табыс", "latin": "Tabys", "key": "t"},
    4: {"cyrillic": "Жатыс", "latin": "Jatys", "key": "j"},
    5: {"cyrillic": "Шығыс", "latin": "Shygys", "key": "sh"},
    6: {"cyrillic": "Көмектес", "latin": "Komektes", "key": "k"},
}

SeptikArg = Union[int, str]


# Helpers -------------------------------------------------------------------


def _vowel_type(stem: str) -> int:
    """Vowel harmony of ``stem`` from its last vowel: 1 = hard, 2 = soft."""
    for char in reversed(stem):
        if char in VOWELS_HARD:
            return _HARD
        if char in VOWELS_SOFT:
            return _SOFT
    return _HARD


def _septik_code(septik: SeptikArg) -> int:
    # bool is a subclass of int; reject it explicitly so jalgau(w, True) fails.
    if isinstance(septik, str):
        code: Optional[int] = SEPTIK_MAP.get(septik.lower())
    elif isinstance(septik, int) and not isinstance(septik, bool):
        code = int(septik)
    else:
        code = None

    if code is None or code not in SEPTIK_NAMES:
        raise ValueError(
            "Invalid septik value. Allowed: 0-6 or 'a', 'i', 'b', 't', 'j', 'sh', 'k'."
        )
    return code


def _hs(vowel_type: int, hard: str, soft: str) -> str:
    return hard if vowel_type == _HARD else soft


# Inflection ----------------------------------------------------------------


def jalgau(word: str, septik: SeptikArg = 0, koptik: bool = False) -> str:
    """Add a plural and/or case suffix to ``word``.

    :param word: Original word, e.g. ``"Серік"``.
    :param septik: Case to put the word in: an int 0-6 (or :class:`Septik`),
        or one of the keys ``'a', 'i', 'b', 't', 'j', 'sh', 'k'``.
        Default is 0 (Атау), which adds no case suffix.
    :param koptik: If true, add the plural suffix (-лар/-лер, -дар/-дер,
        -тар/-тер) before the case suffix.
    :returns: The word with its suffixes, e.g. ``jalgau("Серік", 1) == "Серіктің"``.
    :raises TypeError: If ``word`` is not a string.
    :raises ValueError: If ``septik`` is not a valid case.
    """
    if not isinstance(word, str):
        raise TypeError("Invalid word. It must be a string.")

    if not word:
        return word

    code = _septik_code(septik)

    lower_word = word.lower()
    last_of_word = lower_word[-1]
    vowel_type = _vowel_type(lower_word)

    plural = ""
    if koptik:
        if last_of_word in CONSONANTS_HARD:
            plural = _hs(vowel_type, "тар", "тер")
        elif last_of_word in CONSONANTS_SOFT or last_of_word in "лмнң":
            plural = _hs(vowel_type, "дар", "дер")
        else:
            plural = _hs(vowel_type, "лар", "лер")

    if code == Septik.ATAU:
        return word + plural

    if plural:
        # Every plural suffix ends in vowel + 'р' (лар/лер, тар/тер, дар/дер).
        last = "р"
        second_last = _hs(vowel_type, "а", "е")
    else:
        last = last_of_word
        second_last = lower_word[-2] if len(lower_word) > 1 else ""

    possessive_3rd = second_last == "с" and last in ("ы", "і")
    suffix = ""

    if code == Septik.ILIK:
        if last in CASE1_SET_A:
            suffix = "н"
        elif last in CASE1_SET_B:
            suffix = "д"
        else:
            suffix = "т"
        suffix += _hs(vowel_type, "ы", "і") + "ң"

    elif code == Septik.BARYS:
        if last in CASE2_SET_A:
            suffix = _hs(vowel_type, "ға", "ге")
        elif last in CONSONANTS_HARD:
            suffix = _hs(vowel_type, "қа", "ке")
        elif second_last == "с":
            suffix = _hs(vowel_type, "на", "не")
        elif second_last in ("ы", "і") and last in ("м", "ң"):
            suffix = _hs(vowel_type, "а", "е")

    elif code == Septik.TABYS:
        if last in CASE3_SET_A:
            suffix = _hs(vowel_type, "ды", "ді")
        elif last in CONSONANTS_HARD:
            suffix = _hs(vowel_type, "ты", "ті")
        elif last in CASE3_SET_B:
            suffix = _hs(vowel_type, "ны", "ні")
        elif possessive_3rd:
            suffix = "н"

    elif code == Septik.JATYS:
        if last in CASE4_SET_A:
            suffix = _hs(vowel_type, "да", "де")
        elif last in CONSONANTS_HARD:
            suffix = _hs(vowel_type, "та", "те")
        elif possessive_3rd:
            suffix = _hs(vowel_type, "нда", "нде")

    elif code == Septik.SHYGYS:
        if last in CASE5_SET_A:
            suffix = _hs(vowel_type, "дан", "ден")
        elif last in CONSONANTS_HARD:
            suffix = _hs(vowel_type, "тан", "тен")
        elif last in CASE5_SET_B or possessive_3rd:
            suffix = _hs(vowel_type, "нан", "нен")

    elif code == Septik.KOMEKTES:
        if last in CONSONANTS_SOFT:
            suffix = "бен"
        elif last in CONSONANTS_HARD:
            suffix = "пен"
        else:
            suffix = "мен"

    return word + plural + suffix


# Detection -----------------------------------------------------------------


class _SuffixRule(NamedTuple):
    suffix: str
    code: int
    vowel: int  # 1 = hard, 2 = soft, 0 = either
    check: Callable[[str, str], bool]


def _not_case1(last: str, _second: str) -> bool:
    return last not in CASE1_SET_A and last not in CASE1_SET_B


def _in(charset: frozenset) -> Callable[[str, str], bool]:
    return lambda last, _second: last in charset


# Ordered longest suffix first so e.g. '-н' never matches before '-нан'.
_SUFFIX_RULES = (
    # 1. Ілік: ның/нің, дың/дің, тың/тің
    _SuffixRule("ның", 1, 1, _in(CASE1_SET_A)),
    _SuffixRule("нің", 1, 2, _in(CASE1_SET_A)),
    _SuffixRule("дың", 1, 1, _in(CASE1_SET_B)),
    _SuffixRule("дің", 1, 2, _in(CASE1_SET_B)),
    _SuffixRule("тың", 1, 1, _not_case1),
    _SuffixRule("тің", 1, 2, _not_case1),
    # 4. Жатыс after 3rd-person possessive: нда/нде
    _SuffixRule("нда", 4, 1, lambda l, s: s == "с" and l == "ы"),
    _SuffixRule("нде", 4, 2, lambda l, s: s == "с" and l == "і"),
    # 5. Шығыс: нан/нен, дан/ден, тан/тен
    _SuffixRule("нан", 5, 1, lambda l, s: l in CASE5_SET_B or (s == "с" and l == "ы")),
    _SuffixRule("нен", 5, 2, lambda l, s: l in CASE5_SET_B or (s == "с" and l == "і")),
    _SuffixRule("дан", 5, 1, _in(CASE5_SET_A)),
    _SuffixRule("ден", 5, 2, _in(CASE5_SET_A)),
    _SuffixRule("тан", 5, 1, _in(CONSONANTS_HARD)),
    _SuffixRule("тен", 5, 2, _in(CONSONANTS_HARD)),
    # 6. Көмектес: бен, пен, мен (no vowel harmony)
    _SuffixRule("бен", 6, 0, _in(CONSONANTS_SOFT)),
    _SuffixRule("пен", 6, 0, _in(CONSONANTS_HARD)),
    _SuffixRule(
        "мен", 6, 0, lambda l, s: l not in CONSONANTS_SOFT and l not in CONSONANTS_HARD
    ),
    # 2. Барыс: на/не, ға/ге, қа/ке
    _SuffixRule("на", 2, 1, lambda l, s: s == "с" and l == "ы"),
    _SuffixRule("не", 2, 2, lambda l, s: s == "с" and l == "і"),
    _SuffixRule("ға", 2, 1, _in(CASE2_SET_A)),
    _SuffixRule("ге", 2, 2, _in(CASE2_SET_A)),
    _SuffixRule("қа", 2, 1, _in(CONSONANTS_HARD)),
    _SuffixRule("ке", 2, 2, _in(CONSONANTS_HARD)),
    # 3. Табыс: ды/ді, ты/ті, ны/ні
    _SuffixRule("ды", 3, 1, _in(CASE3_SET_A)),
    _SuffixRule("ді", 3, 2, _in(CASE3_SET_A)),
    _SuffixRule("ты", 3, 1, _in(CONSONANTS_HARD)),
    _SuffixRule("ті", 3, 2, _in(CONSONANTS_HARD)),
    _SuffixRule("ны", 3, 1, _in(CASE3_SET_B)),
    _SuffixRule("ні", 3, 2, _in(CASE3_SET_B)),
    # 4. Жатыс: да/де, та/те
    _SuffixRule("да", 4, 1, _in(CASE4_SET_A)),
    _SuffixRule("де", 4, 2, _in(CASE4_SET_A)),
    _SuffixRule("та", 4, 1, _in(CONSONANTS_HARD)),
    _SuffixRule("те", 4, 2, _in(CONSONANTS_HARD)),
    # Single-letter possessive forms: Барыс а/е after -ым/-ің, Табыс н after -сы/-сі
    _SuffixRule("а", 2, 1, lambda l, s: s == "ы" and l in ("м", "ң")),
    _SuffixRule("е", 2, 2, lambda l, s: s == "і" and l in ("м", "ң")),
    _SuffixRule("н", 3, 0, lambda l, s: s == "с" and l in ("ы", "і")),
)


def _detect_code(word: str) -> int:
    lower_word = word.strip().lower()
    for rule in _SUFFIX_RULES:
        if not lower_word.endswith(rule.suffix):
            continue
        stem = lower_word[: -len(rule.suffix)]
        if not stem:
            continue
        if rule.vowel and rule.vowel != _vowel_type(stem):
            continue
        second_last = stem[-2] if len(stem) >= 2 else ""
        if rule.check(stem[-1], second_last):
            return rule.code
    return 0  # Атау


@overload
def get_jalgau(source_word: str) -> SeptikInfo: ...
@overload
def get_jalgau(source_word: str, target_word: str) -> str: ...


def get_jalgau(
    source_word: str, target_word: Optional[str] = None
) -> Union[SeptikInfo, str]:
    """Detect the case (септік) of ``source_word``.

    :param source_word: Word to detect the case from, e.g. ``"Серіктің"``.
    :param target_word: Optional word to put into the detected case,
        e.g. ``"Алмаз"``.
    :returns: Without ``target_word``, a dict such as
        ``{"septik": "Ілік", "latin": "Ilik", "key": "i", "code": 1}``.
        With ``target_word``, that word inflected into the detected case,
        e.g. ``get_jalgau("Серіктің", "Алмаз") == "Алмаздың"``.
    :raises TypeError: If ``source_word`` is not a string.
    """
    if not isinstance(source_word, str):
        raise TypeError("Invalid sourceWord. It must be a string.")

    code = _detect_code(source_word)

    if target_word is not None:
        return jalgau(target_word, code)

    info = SEPTIK_NAMES[code]
    return {
        "septik": info["cyrillic"],
        "latin": info["latin"],
        "key": info["key"],
        "code": code,
    }
