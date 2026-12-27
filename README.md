# Game Market Intelligence

A Tableau portfolio project exploring how game genres and platforms perform across regional markets. Inspired by cognitive science and product strategy: what do historical purchases tell us about demand, and where is the evidence insufficient to infer player preference?

## Research question
How do genre-level sales mixes differ across North America, Europe and Japan, and how might a game publisher use those differences to prioritize further product research?

Data: [Gregory Smith, Video Game Sales (Kaggle)](https://www.kaggle.com/datasets/gregorut/videogamesales), scraped from VGChartz in 2016. One row is a title-platform release; sales are millions of units, not revenue. Historical coverage, threshold selection, rounding and missing values prevent generalizing to all games or current player populations. The source license is listed as unknown, so raw data is not included in this repository.

## Reproduce
1. Download `vgsales.csv` from Kaggle into `data/`.
2. Run `python3 src/prepare.py data/vgsales.csv data/`.
3. Follow [Tableau dashboard specification](tableau/dashboard.md).
4. Run `python3 -m unittest discover -s tests -v`.

The Tableau workbook and publication URL are pending authoring and verification.
