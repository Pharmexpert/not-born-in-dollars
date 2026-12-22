# Method

## Who is in the sample

117 countries and territories with more than one million people in 2024. Left out: the United States, countries that use the dollar or changed to it, members of the euro up to 2025, and countries whose official exchange rate or price index could not be used for long stretches (the lists are at the top of `tests.py`). Several of the worst currency disasters of our time are in that last group, so dollar notes probably did better there than these averages suggest.

A country enters a test only when every year of the period is recorded, so the number of countries changes from test to test.

## Assumptions

- Every exchange rate, price and asset value is the average for a calendar year.
- **World shares** are American shares with dividends, less two percentage points a year (`LAG = 0.02`) and half a point for costs (`FEE = 0.005`). No free record of world shares covers the whole period.
- **Bonds** are American ten-year government bonds rebuilt from their yields, less half a point.
- **Deposits** earn the average rate reported for the country, are renewed yearly and are never lost in a bank failure. Gaps of one or two years are filled with a straight line.
- **Rounding in the public copies.** The files keep five decimals, so very old prices and exchange rates of countries that struck zeros off their money are printed as 0.00003 or 0. A price index below 0.1 is rebuilt backwards from the yearly rate of inflation. An exchange rate below 0.001 counts as missing. This removes some years before 1995 for seventeen countries, many of them years of very high inflation.
- **Dollar deposits** earn the effective federal funds rate. Real banks often pay less.
- **Tax**, the difference between buying and selling prices, and street exchange rates are ignored.
- **A storm** is a year in which the dollar rose 20% or more on the year before. Countries with none from 1995 to 2025 are called calm, those with one to three mixed, those with four or more stormy.
- **The saver** sets aside the same buying power at the start of each year. The result is what is left divided by what was put in, both in local buying power.
- **The multiple** is the smallest sum, in years of spending, that would have paid the same buying power at the start of each year, with 60% shares and 40% bonds restored yearly.

## Weaknesses

1. There has been one history. Neighbouring starting years share most of the same events, so thousands of cases are not thousands of independent pieces of evidence.
2. The two points taken off American shares matter. In the test of twenty-five times spending from 2000, the share of countries where it was enough is 28% with them, 36% with 1.4 points and 54% with none.
3. Averages hide people, and official figures can be wrong, prices most of all.
4. Every country counts the same, whatever its size.
5. Countries with broken records are missing, and they are not a random selection.
6. Results depend on the starting year. Look at all of them before you quote one.
7. The second programs use the same data, country list and assumptions as the first. They check the arithmetic, not the judgement.
