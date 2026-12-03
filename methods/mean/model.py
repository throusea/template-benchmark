"""A constant baseline for comparison with the linear method."""

from statistics import mean


def fit(rows):
    return {"mean": mean(row["target"] for row in rows)}


def predict(model, x):
    return model["mean"]
