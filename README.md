# qazaq-tili

Kazakh noun inflection for Python: add grammatical case (септік) and plural
(көптік) suffixes with correct vowel harmony, and detect the case of an
inflected word.

## Install

```bash
pip install qazaq-tili
```

For local development:

```bash
pip install -e ".[dev]"
pytest
```

## Usage

```python
from qazaq_tili import jalgau, get_jalgau, Septik

jalgau("Серік", 1)               # 'Серіктің'   (Ілік)
jalgau("кітап", "b")             # 'кітапқа'    (Барыс)
jalgau("бала", Septik.SHYGYS)    # 'баладан'    (Шығыс)
jalgau("бала", koptik=True)      # 'балалар'
jalgau("бала", 1, koptik=True)   # 'балалардың'

get_jalgau("Серіктің")
# {'septik': 'Ілік', 'latin': 'Ilik', 'key': 'i', 'code': 1}

get_jalgau("Серіктің", "Алмаз")  # 'Алмаздың' (same case applied to another word)
```

### Cases

| code | key  | Septik     | Name     |
|------|------|------------|----------|
| 0    | `a`  | `ATAU`     | Атау     |
| 1    | `i`  | `ILIK`     | Ілік     |
| 2    | `b`  | `BARYS`    | Барыс    |
| 3    | `t`  | `TABYS`    | Табыс    |
| 4    | `j`  | `JATYS`    | Жатыс    |
| 5    | `sh` | `SHYGYS`   | Шығыс    |
| 6    | `k`  | `KOMEKTES` | Көмектес |

`jalgau` raises `TypeError` if the word is not a string and `ValueError` for an
unknown case. Case detection in `get_jalgau` is suffix-based, so a bare word
that happens to end like a suffix can be misread.

## License

MIT
