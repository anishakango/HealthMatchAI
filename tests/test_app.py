import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

from healthmatch.paths import ROOT  # noqa: E402

APP = str(ROOT / "app" / "streamlit_app.py")
pytestmark = pytest.mark.data            # needs the files in artifacts/models/
SAMPLE = "45, diabetes + high blood pressure, Cook"


@pytest.fixture
def app():
    return AppTest.from_file(APP, default_timeout=90).run()


def next_step(app):
    app.button(key="next").click().run()
    assert not app.exception


def test_starts_on_step_one(app):
    assert not app.exception
    assert app.radio(key="nav").value == "Start here"
    assert len(app.radio(key="nav").options) == 8                    # start + 2 question steps + 5 tasks
    next_step(app)
    assert len(app.selectbox(key="county").options) == 102


def test_walk_through_all_steps_with_a_sample(app):
    next_step(app)
    app.selectbox(key="sample").set_value(SAMPLE).run()
    assert app.number_input(key="age").value == 45
    next_step(app)
    assert set(app.session_state["conditions"]) == {"DIABDX_M18", "HIBPDX"}   # answers survive between steps
    assert any("Diabetes" in m.value for m in app.sidebar.markdown)                 # shown as tags
    headers = []
    for _ in range(5):
        next_step(app)
        headers.append(app.header[0].value)
    assert [h.split(":")[0] for h in headers] == [f"Task {i}" for i in range(1, 6)]
    assert app.metric[0].value                                        # a recommended plan is shown
    app.button(key="restart").click().run()
    assert app.radio(key="nav").value == "Start here"


def test_back_button(app):
    next_step(app)
    app.button(key="back").click().run()
    assert app.radio(key="nav").value == "Start here"
