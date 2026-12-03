"""Ordinary least squares for the template's two-column example."""

from statistics import mean


def fit(rows):
    mean_x = mean(row["x"] for row in rows)
    mean_y = mean(row["target"] for row in rows)
    variance = sum((row["x"] - mean_x) ** 2 for row in rows)
    if variance == 0:
        raise ValueError("linear needs at least two distinct training x values")
    covariance = sum((row["x"] - mean_x) * (row["target"] - mean_y) for row in rows)
    slope = covariance / variance
    return {"slope": slope, "intercept": mean_y - slope * mean_x}


def predict(model, x):
    return model["slope"] * x + model["intercept"]
