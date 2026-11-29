import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

from healthmatch.paths import ROOT  # noqa: E402
from healthmatch.recommend import DISCLAIMER  # noqa: E402

APP = str(ROOT / "app" / "streamlit_app.py")
pytestmark = pytest.mark.data            # needs the files in artifacts/models/


@pytest.fixture
def app():
    return AppTest.from_file(APP, default_timeout=90).run()


def test_four_sections_and_disclaimer(app):
    assert not app.exception
    assert len(app.tabs) == 4
    assert any(c.value == DISCLAIMER for c in app.caption)
    assert len(app.selectbox(key="county").options) == 102


def test_starts_on_a_sample_with_three_plans(app):
    assert app.checkbox(key="DIABDX_M18").value and app.number_input(key="age").value == 45
    assert len(app.dataframe) == 1 and len(app.dataframe[0].value) >= 3
    assert any("Save about" in m.value for m in app.markdown)


def test_picking_a_sample_fills_the_answers(app):
    app.selectbox(key="sample").set_value("36, asthma, Champaign").run()
    assert not app.exception
    assert app.number_input(key="age").value == 36 and app.checkbox(key="ASTHDX").value
    assert not app.checkbox(key="DIABDX_M18").value and app.selectbox(key="county").value == "17019"


def test_changing_an_answer_updates_results(app):
    before = app.metric[0].value
    app.selectbox(key="sample").set_value("My own answers").run()
    app.checkbox(key="DIABDX_M18").uncheck().run()
    app.checkbox(key="HIBPDX").uncheck().run()
    assert not app.exception and app.metric[0].value != before
