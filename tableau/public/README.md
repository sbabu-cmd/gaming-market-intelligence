# Public workbook inputs

The packaged workbook contains two small tables of calculated results. Anyone can inspect the [genre statistics](Genres.csv) and [publisher statistics](Publishers.csv) here. The underlying source has [unknown redistribution terms](../../reports/source.md), so the package excludes the source CSV, individual reviews, title names, game-level sales, release IDs and record-level extracts. The XML file here is an intermediate build input.

## How to interpret the numbers

- Genre totals count each title-platform-year release once. Millions and Median use worldwide units in millions. Recent is the percentage of units within the 2010–2016 release cohort and Share is the all-year percentage. A 2010 release contributes all its observed sales, regardless of when people bought it.
- Regional percentages use each market's own total. The corresponding index divides that percentage by the genre's share of pooled regional sales. An index of two means the genre takes twice as much of that market as it does worldwide.
- Players and Critics are simple averages on a 100-point scale among releases with that score. Paired is the count with both, Gap is the average paired player score minus the critic score, and Coverage is the percent with player ratings. Eligible and Flagged count releases passing the [screen](../../README.md). Counts depend on how many games were released and reviewed in each genre.
- For the ten largest publishers, Percent measures worldwide unit share. Average is millions per release. GenreHHI and DeviceHHI sum squared sales fractions within each publisher. A value of 1 means all the publisher’s observed units came from a single genre or platform. EA, Sony CE, Take-Two, Konami and Namco Bandai are abbreviated display names.
- Metrics use full precision before rounding to three decimal places. Filtering highlights existing comparisons and does not change market denominators.

## Build

Run the main pipeline through query.py. From the repository root run the following commands on a machine supported by the Tableau Hyper API.

```sh
python -m pip install tableauhyperapi==0.0.27579
python src/public.py
python src/package.py
python -m unittest discover -s tests
```

The packager reads only this folder. It compares every extract row with the aggregate CSV before archiving it. Publish only the packaged Gaming Intelligence workbook. Keep the separate local Intelligence.twb analysis private.
