"""Retrospective cumulative sales in millions, with title-disjoint cohorts."""

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestRegressor
from .warehouse import write_report


def cohorts(df):
    year = df.Year_of_Release
    a, b, c = [
        df[m].dropna(subset=["Name", "Global_Sales"])
        for m in [year < 2010, year.between(2010, 2012), year.between(2013, 2015)]
    ]
    return a[~a.Name.isin(pd.concat([b, c]).Name)], b[~b.Name.isin(c.Name)], c


def main():
    a, b, c = cohorts(pd.read_csv("data/processed/releases.csv"))
    cols = ["Platform", "Genre", "Publisher"]
    enc = OneHotEncoder(handle_unknown="ignore", min_frequency=10).fit(a[cols])
    y = a.Global_Sales
    report = dict(sizes=list(map(len, [a, b, c])), models={})
    for name, model in [
        ("median", None),
        ("ridge", Ridge(alpha=8)),
        (
            "forest",
            RandomForestRegressor(n_estimators=80, min_samples_leaf=12, random_state=4),
        ),
    ]:
        if model is not None:
            model.fit(enc.transform(a[cols]), np.log1p(y))

        def predict(d):
            return (
                np.maximum(0, np.expm1(model.predict(enc.transform(d[cols]))))
                if model is not None
                else np.full(len(d), y.median())
            )

        radius = np.sort(abs(b.Global_Sales - predict(b)))[
            int(np.ceil(0.9 * (len(b) + 1))) - 1
        ]
        err = abs(c.Global_Sales - predict(c))
        report["models"][name] = dict(
            mae=err.mean(),
            rmse=np.sqrt((err**2).mean()),
            radius90=radius,
            coverage=(err <= radius).mean(),
            by_genre=err.groupby(c.Genre).mean().to_dict(),
        )
    write_report("commercial", report)


if __name__ == "__main__":
    main()
