import pytest

from qazaq_tili import Septik, get_jalgau, jalgau


@pytest.mark.parametrize(
    "word, septik, expected",
    [
        # Ілік
        ("Серік", 1, "Серіктің"),
        ("Алмаз", 1, "Алмаздың"),
        ("бала", 1, "баланың"),
        ("үй", 1, "үйдің"),
        # Барыс
        ("кітап", 2, "кітапқа"),
        ("үй", 2, "үйге"),
        ("мектеп", 2, "мектепке"),
        ("бала", 2, "балаға"),
        # Табыс
        ("кітап", 3, "кітапты"),
        ("бала", 3, "баланы"),
        ("үй", 3, "үйді"),
        # Жатыс
        ("мектеп", 4, "мектепте"),
        ("қала", 4, "қалада"),
        # Шығыс
        ("қала", 5, "қаладан"),
        ("нан", 5, "наннан"),
        ("мектеп", 5, "мектептен"),
        # Көмектес
        ("Алмаз", 6, "Алмазбен"),
        ("Серік", 6, "Серікпен"),
        ("бала", 6, "баламен"),
        # Атау adds nothing
        ("кітап", 0, "кітап"),
    ],
)
def test_jalgau_cases(word, septik, expected):
    assert jalgau(word, septik) == expected


@pytest.mark.parametrize(
    "word, expected",
    [("бала", "балалар"), ("үй", "үйлер"), ("қол", "қолдар"), ("кітап", "кітаптар")],
)
def test_jalgau_plural(word, expected):
    assert jalgau(word, koptik=True) == expected


@pytest.mark.parametrize(
    "septik, expected",
    [
        (1, "балалардың"),
        (2, "балаларға"),
        (3, "балаларды"),
        (4, "балаларда"),
        (5, "балалардан"),
        (6, "балалармен"),
    ],
)
def test_jalgau_plural_with_case(septik, expected):
    assert jalgau("бала", septik, koptik=True) == expected


@pytest.mark.parametrize("key, code", [("a", 0), ("i", 1), ("b", 2), ("t", 3), ("j", 4), ("sh", 5), ("K", 6)])
def test_jalgau_accepts_string_keys(key, code):
    assert jalgau("Серік", key) == jalgau("Серік", code)


def test_jalgau_accepts_enum():
    assert jalgau("Серік", Septik.ILIK) == "Серіктің"


def test_jalgau_keeps_original_casing():
    assert jalgau("СЕРІК", 1) == "СЕРІКтің"


def test_jalgau_empty_word():
    assert jalgau("", 3) == ""


def test_jalgau_rejects_non_string_word():
    with pytest.raises(TypeError):
        jalgau(123, 1)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", [7, -1, "x", "", True, None, 1.0])
def test_jalgau_rejects_invalid_septik(bad):
    with pytest.raises(ValueError):
        jalgau("Серік", bad)


def test_get_jalgau_detects_case():
    assert get_jalgau("Серіктің") == {"septik": "Ілік", "latin": "Ilik", "key": "i", "code": 1}


def test_get_jalgau_applies_case_to_target():
    assert get_jalgau("Серіктің", "Алмаз") == "Алмаздың"
    assert get_jalgau("Қаладан", "мектеп") == "мектептен"


def test_get_jalgau_nominative():
    assert get_jalgau("кітап")["code"] == 0
    assert get_jalgau("")["code"] == 0


def test_get_jalgau_ignores_whitespace_and_case():
    assert get_jalgau("  ҚАЛАДАН ")["code"] == 5


@pytest.mark.parametrize("word", ["Серік", "Алмаз", "кітап", "мектеп", "үй", "қала"])
@pytest.mark.parametrize("septik", range(1, 7))
def test_get_jalgau_round_trip(word, septik):
    assert get_jalgau(jalgau(word, septik))["code"] == septik


def test_get_jalgau_rejects_non_string():
    with pytest.raises(TypeError):
        get_jalgau(None)  # type: ignore[arg-type]
