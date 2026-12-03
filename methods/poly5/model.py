"""Fit a degree-five polynomial in a normalized input coordinate."""


def fit(rows):
    import numpy as np

    x = np.array([row["x"] for row in rows])
    y = np.array([row["target"] for row in rows])
    center = float(x.mean())
    scale = float(x.std()) or 1.0
    design = np.polynomial.polynomial.polyvander((x - center) / scale, 5)
    coefficients = np.linalg.lstsq(design, y, rcond=None)[0]
    return {"center": center, "scale": scale, "coefficients": coefficients.tolist()}


def predict(model, x):
    normalized = (x - model["center"]) / model["scale"]
    value = 0.0
    for coefficient in reversed(model["coefficients"]):
        value = value * normalized + coefficient
    return value
