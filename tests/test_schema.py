from healthmatch import paths, schema


def test_model_inputs_unique_and_exclude_target():
    assert len(schema.MODEL_INPUTS) == len(set(schema.MODEL_INPUTS))
    assert schema.TARGET not in schema.MODEL_INPUTS


def test_model_inputs_have_no_leakage():
    # Spending (EXP), utilization (TOT/V) and keys/weights must never be model inputs.
    leaky = [c for c in schema.MODEL_INPUTS if "EXP" in c or c.endswith("TOTV23") or c.endswith("TOT23")]
    assert leaky == []
    assert not set(schema.MODEL_INPUTS) & (schema.ID_COLUMNS | schema.SURVEY_DESIGN)


def test_health_status_uses_round_one_only():
    assert all(c.endswith("31") for c in schema.HEALTH_STATUS)


def test_data_lives_under_artifacts():
    for folder in (paths.RAW, paths.PROCESSED, paths.REFERENCE, paths.MODELS, paths.DOCS):
        assert folder.is_relative_to(paths.ARTIFACTS)
