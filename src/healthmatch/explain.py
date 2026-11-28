"""SHAP values: which inputs pushed a prediction up or down."""
import numpy as np
import pandas as pd
import shap
from sklearn.compose import TransformedTargetRegressor
from sklearn.pipeline import Pipeline


def _split(pipe: Pipeline):
    prep, model = pipe.named_steps["prep"], pipe.named_steps["model"]
    if isinstance(model, TransformedTargetRegressor):
        model = model.regressor_          # explain the inner model (log or dollar units)
    return prep, model


def _transformed(prep, X: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(prep.transform(X), columns=prep.get_feature_names_out(), index=X.index)


def shap_values(pipe: Pipeline, X: pd.DataFrame, background: pd.DataFrame) -> shap.Explanation:
    prep, model = _split(pipe)
    data = _transformed(prep, background)
    try:
        explainer = shap.Explainer(model, data)            # picks Tree or Linear explainer
    except TypeError:                                      # neural net, two-part: explain the output function
        explainer = shap.Explainer(getattr(model, "predict_proba", model.predict), data)
    return explainer(_transformed(prep, X))


def top_factors(pipe: Pipeline, row: pd.DataFrame, background: pd.DataFrame,
                k: int = 5, class_index: int = -1) -> list[tuple[str, float]]:
    """The k inputs with the largest push on one person's prediction (for classifiers: the last class)."""
    explanation = shap_values(pipe, row, background)
    values = explanation.values[0]
    if values.ndim == 2:                  # some classifiers give one column per class
        values = values[:, class_index]
    order = np.argsort(-np.abs(values))[:k]
    return [(explanation.feature_names[i], float(values[i])) for i in order]
