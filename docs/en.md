# qazaq-tili

Declension of Kazakh words by grammatical case (септіктер) and case detection from a word's ending. No dependencies, Python 3.8+.

[Русский](../README.md) · [Қазақша](kz.md)

```python
jalgau('Алмас', 'b')               # 'Алмасқа'
jalgau('кітап', 'sh', koptik=True)  # 'кітаптардан'
get_jalgau('Серіктің')             # {'septik': 'Ілік', 'latin': 'Ilik', 'key': 'i', 'code': 1}
```

## Installation

```bash
pip install qazaq-tili
```

## Import

```python
from qazaq_tili import jalgau, get_jalgau
# or together with the case enum
from qazaq_tili import jalgau, get_jalgau, Septik
```

The package is installed as `qazaq-tili` but imported as `qazaq_tili` (with an underscore).

## Cases

A case can be given as a number, a string key or a `Septik` value:

| Code |  Key   | `Septik`            | Name     | Latin    | English equivalent       | Questions              | Endings                          |
| :--: | :----: | ------------------- | -------- | -------- | ------------------------ | ---------------------- | -------------------------------- |
| `0`  | `'a'`  | `Septik.ATAU`       | Атау     | Atau     | Nominative               | кім? не?               | —                                |
| `1`  | `'i'`  | `Septik.ILIK`       | Ілік     | Ilik     | Genitive                 | кімнің? ненің?         | -ның/-нің, -дың/-дің, -тың/-тің  |
| `2`  | `'b'`  | `Septik.BARYS`      | Барыс    | Barys    | Dative                   | кімге? неге? қайда?    | -ға/-ге, -қа/-ке, -на/-не, -а/-е |
| `3`  | `'t'`  | `Septik.TABYS`      | Табыс    | Tabys    | Accusative               | кімді? нені?           | -ны/-ні, -ды/-ді, -ты/-ті, -н    |
| `4`  | `'j'`  | `Septik.JATYS`      | Жатыс    | Jatys    | Locative                 | кімде? неде? қайда?    | -да/-де, -та/-те, -нда/-нде      |
| `5`  | `'sh'` | `Septik.SHYGYS`     | Шығыс    | Shygys   | Ablative                 | кімнен? неден? қайдан? | -дан/-ден, -тан/-тен, -нан/-нен  |
| `6`  | `'k'`  | `Septik.KOMEKTES`   | Көмектес | Komektes | Instrumental / comitative | кіммен? немен?        | -мен, -бен, -пен                 |

## `jalgau(word, septik=0, koptik=False)`

Puts a word into the given case. The hard or soft form of the ending is chosen automatically (vowel harmony).

| Parameter | Type                     | Description                                                                   |
| --------- | ------------------------ | ----------------------------------------------------------------------------- |
| `word`    | `str`                    | The word in its base form                                                     |
| `septik`  | `int \| str \| Septik`   | Case: `0–6`, `'a'`, `'i'`, `'b'`, `'t'`, `'j'`, `'sh'`, `'k'` or a `Septik`   |
| `koptik`  | `bool`                   | `True` adds the plural ending                                                 |

```python
jalgau('қала', 'j')            # 'қалада'
jalgau('мектеп', 'b')          # 'мектепке'
jalgau('Әлия', 'i')            # 'Әлияның'
jalgau('Айгүл', 'k')           # 'Айгүлмен'
jalgau('Мұрат', 2)             # 'Мұратқа'
jalgau('Серік', Septik.ILIK)   # 'Серіктің'
```

Plural:

```python
jalgau('кітап', koptik=True)         # 'кітаптар'
jalgau('кітап', 'i', koptik=True)    # 'кітаптардың'
jalgau('адам', 'b', koptik=True)     # 'адамдарға'
jalgau('мектеп', 'j', koptik=True)   # 'мектептерде'
```

## `get_jalgau(source_word, target_word=None)`

Detects a word's case from its ending. Returns a dict:

```python
get_jalgau('Серіктің')  # {'septik': 'Ілік',  'latin': 'Ilik',   'key': 'i',  'code': 1}
get_jalgau('қаладан')   # {'septik': 'Шығыс', 'latin': 'Shygys', 'key': 'sh', 'code': 5}
get_jalgau('Серік')     # {'septik': 'Атау',  'latin': 'Atau',   'key': 'a',  'code': 0}
```

If you pass a second word, the function returns it in the same case:

```python
get_jalgau('Серіктің', 'Алмаз')  # 'Алмаздың'
get_jalgau('мектепте', 'қала')   # 'қалада'
get_jalgau('Айгүлге', 'Мұрат')   # 'Мұратқа'
```

## Examples

```python
from qazaq_tili import jalgau

# Notification text ("5000 ₸ transferred from Almas to Serik")
msg = f"{jalgau('Алмас', 'sh')} {jalgau('Серік', 'b')} 5000 ₸ аударылды"
# 'Алмастан Серікке 5000 ₸ аударылды'

# All forms of a word
forms = [jalgau('қала', k) for k in ['a', 'i', 'b', 't', 'j', 'sh', 'k']]
# ['қала', 'қаланың', 'қалаға', 'қаланы', 'қалада', 'қаладан', 'қаламен']
```

## Errors

- `TypeError` if `word` or `source_word` is not a string.
- `ValueError` if the case is unknown: for example `7`, `'x'`, the string `'1'` instead of the number `1`, or `True`.

```python
try:
    jalgau('қала', 7)
except ValueError as e:
    print(e)  # Invalid septik value. Allowed: 0-6 or 'a', 'i', 'b', 't', 'j', 'sh', 'k'.
```

## Good to know

- Pass `jalgau` the word in its base form, without extra spaces (use `.strip()`).
- The ending is always added in lowercase: `jalgau('АЛМАС', 'i')` → `'АЛМАСтың'`.
- `get_jalgau` detects the case from the ending only, so a base-form word with a similar ending can be misread: for example, `get_jalgau('Қазақстан')` → Шығыс.

## Development

```bash
pip install -e ".[dev]"
pytest
```

## License

MIT
