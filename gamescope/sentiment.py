"""Train on machine labels. Evaluate against English human labels by span."""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, cohen_kappa_score
from sklearn.decomposition import NMF
from .warehouse import read, write_report, SPAN, STORE
from .language import encode
import numpy as np
import pandas as pd


def split(d):
    d = d[d.language == "english"]
    gold = d[d.human]
    train = d[~d.human & ~d.review_id.isin(gold.review_id)].drop_duplicates(
        SPAN, keep=False
    )
    consistent = (
        gold.groupby(SPAN)[["subject", "polarity"]].transform("nunique").max(axis=1)
        == 1
    )
    test = gold[consistent].drop_duplicates(SPAN)
    train = train[~train.claim.str.lower().isin(test.claim.str.lower())]
    return train, test


def metrics(y, p):
    classes = sorted(set(y) | set(p))
    report = classification_report(
        y, p, labels=classes, output_dict=True, zero_division=0
    )
    return dict(
        accuracy=report["accuracy"],
        macro_f1=report["macro avg"]["f1-score"],
        classes=classes,
        matrix=confusion_matrix(y, p, labels=classes).tolist(),
        by_class={c: report[c] for c in classes},
    )


def run():
    data = read("labels")
    train, test = split(data)
    gold = data[data.human & (data.language == "english")]
    pairs = gold.merge(gold, on=SPAN).query("produced_by_x < produced_by_y")
    result = dict(
        train=len(train),
        test=len(test),
        test_reviews=test.review_id.nunique(),
        paired=len(pairs),
        human_kappa={
            k: cohen_kappa_score(pairs[k + "_x"], pairs[k + "_y"])
            for k in ["subject", "polarity"]
        },
    )
    vec = TfidfVectorizer(
        ngram_range=(1, 2),
        min_df=4,
        max_features=22000,
        sublinear_tf=True,
        stop_words="english",
    )
    a, b = vec.fit_transform(train.claim), vec.transform(test.claim)
    topics = NMF(n_components=6, random_state=41, max_iter=300).fit(a)
    result["themes"] = [
        vec.get_feature_names_out()[r.argsort()[-6:][::-1]].tolist()
        for r in topics.components_
    ]
    # Equal size for the two feature sets. Keep model selection away from the gold labels.
    sample = np.random.default_rng(22).permutation(len(train))[:6000]
    dense = encode(train.claim.iloc[sample].tolist() + test.claim.tolist())
    for k in ["polarity", "subject"]:

        def labels(s):
            if k == "polarity":
                return s
            return s.where(
                s.isin(
                    ["gameplay", "difficulty", "story", "bugs", "verdict", "offtopic"]
                ),
                "other",
            )

        y = labels(train[k]).iloc[sample]
        truth = labels(test[k])
        result[k] = {"majority": metrics(truth, [y.mode().iat[0]] * len(test))}
        for name, X, Z in [
            ("tfidf", a[sample], b),
            ("minilm", dense[: len(sample)], dense[len(sample) :]),
        ]:
            clf = LogisticRegression(max_iter=500, C=3, class_weight="balanced").fit(
                X, y
            )
            result[k][name] = metrics(truth, clf.predict(Z))
    write_report("nlp", result)
    print(
        {
            k: {m: round(v["macro_f1"], 3) for m, v in result[k].items()}
            for k in ["polarity", "subject"]
        }
    )


if __name__ == "__main__":
    run()
