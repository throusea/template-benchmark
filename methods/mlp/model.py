"""A two-hidden-layer tanh MLP with full-batch Adam on the CPU."""

from math import isfinite, sqrt


DEFAULTS = {"width": 32, "epochs": 2000, "learning_rate": 0.01, "seed": 7}


def fit(rows, *, width, epochs, learning_rate, seed, on_epoch=None, log_every=1):
    import numpy as np

    if width < 1 or epochs < 1 or seed < 0:
        raise ValueError("MLP width and epochs must be positive, and seed must be nonnegative")
    if not isfinite(learning_rate) or learning_rate <= 0:
        raise ValueError("MLP learning rate must be finite and positive")

    x = np.array([[row["x"]] for row in rows])
    y = np.array([[row["target"]] for row in rows])
    x_center, x_scale = float(x.mean()), float(x.std()) or 1.0
    y_center, y_scale = float(y.mean()), float(y.std()) or 1.0
    x = (x - x_center) / x_scale
    y = (y - y_center) / y_scale

    rng = np.random.default_rng(seed)
    shapes = ((1, width), (width, width), (width, 1))
    weights = [rng.normal(0, sqrt(2 / (n_in + n_out)), (n_in, n_out)) for n_in, n_out in shapes]
    biases = [np.zeros(weight.shape[1]) for weight in weights]
    arrays = weights + biases
    velocity = [np.zeros_like(array) for array in arrays]
    squared = [np.zeros_like(array) for array in arrays]

    for epoch in range(1, epochs + 1):
        h1 = np.tanh(x @ weights[0] + biases[0])
        h2 = np.tanh(h1 @ weights[1] + biases[1])
        error = h2 @ weights[2] + biases[2] - y
        delta3 = 2 * error / len(y)
        delta2 = (delta3 @ weights[2].T) * (1 - h2**2)
        delta1 = (delta2 @ weights[1].T) * (1 - h1**2)
        gradients = (x.T @ delta1, h1.T @ delta2, h2.T @ delta3,
                     delta1.sum(axis=0), delta2.sum(axis=0), delta3.sum(axis=0))

        # Adam's bias correction uses the same epoch index for all parameters.
        for array, momentum, variance, gradient in zip(arrays, velocity, squared, gradients):
            momentum[:] = 0.9 * momentum + 0.1 * gradient
            variance[:] = 0.999 * variance + 0.001 * gradient**2
            array -= learning_rate * (momentum / (1 - 0.9**epoch)) / (np.sqrt(variance / (1 - 0.999**epoch)) + 1e-8)

        if on_epoch is not None and (epoch in (1, epochs) or epoch % log_every == 0):
            # Score the updated weights in the original target units, including the saved final weights.
            updated = np.tanh(np.tanh(x @ weights[0] + biases[0]) @ weights[1] + biases[1])
            residual = (updated @ weights[2] + biases[2] - y) * y_scale
            on_epoch(epoch, float(np.mean(residual**2)))

    if not all(np.isfinite(array).all() for array in arrays):
        raise ValueError("MLP training produced non-finite weights; reduce the learning rate")
    return {"x_center": x_center, "x_scale": x_scale, "y_center": y_center, "y_scale": y_scale,
            "weights": [weight.tolist() for weight in weights], "biases": [bias.tolist() for bias in biases]}


def predict_many(model, inputs):
    import numpy as np

    x = (np.asarray(inputs).reshape(-1, 1) - model["x_center"]) / model["x_scale"]
    w1, w2, w3 = (np.asarray(weight) for weight in model["weights"])
    b1, b2, b3 = (np.asarray(bias) for bias in model["biases"])
    hidden = np.tanh(np.tanh(x @ w1 + b1) @ w2 + b2)
    return ((hidden @ w3 + b3) * model["y_scale"] + model["y_center"]).ravel().tolist()


def predict(model, x):
    return predict_many(model, [x])[0]
