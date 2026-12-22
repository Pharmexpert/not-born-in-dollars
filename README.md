# Not Born in Dollars: the tests behind the book

This is the code, the data and the result tables for the second edition of *Not Born in Dollars* by Akmalkhodja Zaynidinov.

The book takes thirteen famous rules about money and tests them on real prices, interest rates and exchange rates from up to 117 countries. If you doubt a figure in it, you can check it here.

## Run it

You need Python 3.11 or later and an internet connection the first time.

```
pip install -r requirements.txt
python run_all.py
```

It takes two or three minutes. The first step downloads one file of American share prices that we do not republish (see [DATA_SOURCES.md](DATA_SOURCES.md)). The last step compares 35 figures printed in the book with the results on your computer and says whether they match.

## What is here

| File | What it does |
|---|---|
| `tests.py` | Chapters 1 to 7 and 9: saving for twenty years, single years, the emergency fund, twenty-five times spending, crashes, the savings rate |
| `tests_extra.py` | Calm, mixed and stormy countries; mixtures of shares, gold and deposits; spending that bends |
| `tests_new.py` | Chapters 10 to 12: how long is long, money with a date, all at once or little by little, borrowing in dollars |
| `tests_books.py` | Chapters 8 and 13 and parts of 2, 5 and 9: a tenth of income, starting early, borrowing to invest, doubling, the best years |
| `tests_review.py` | How far the conclusions move when the assumptions or starting years change |
| `tests_more.py` | The newer tests in Chapters 3, 5, 6 and 8: the climate map without hindsight, dollars bought after a storm, a floor and a share, the coffee money, prices counted in dollars |
| `check.py`, `check_books.py`, `check_more.py` | The main results computed a second time by separately written programs |
| `countries.py` | The thirty country pages of Chapter 21 |
| `figures.py` | The charts |
| `verify_book.py` | Compares the figures in the book with your results |
| `data/`, `results/` | What goes in and what comes out |

[METHOD.md](METHOD.md) gives the assumptions and the weaknesses. Please read the weaknesses.

## Found a mistake?

Open an issue. Say which chapter and which figure, and what you got instead.

## Who did the arithmetic

The author takes responsibility for the book and for what is published here. The tests were designed, programmed and run with the help of an AI tool.

## Licence

- **Code:** MIT, see [LICENSE](LICENSE).
- **Result tables in `results/`:** CC BY 4.0. Please credit *Not Born in Dollars*, second edition, and the World Bank.
- **Data in `data/`:** the terms of each source, see [DATA_SOURCES.md](DATA_SOURCES.md).

The text of the book is not part of this repository and is not covered by these licences.

Nothing here is financial advice. Past results are not a promise.
