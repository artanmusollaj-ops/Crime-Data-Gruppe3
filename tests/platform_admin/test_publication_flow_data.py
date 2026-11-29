"""A scheduled source run shows no pending Git steps.

On 28.11.2026 the first scheduled run under the console (S-10) was approved
by the quality gate and published, but the request view still listed "Pull
Request: Ausstehend" and "Git-Merge: Ausstehend". Git belongs only to mapping
and settings revisions (``release_flow.requires_git``); a source run has
resource ``data``. Since 29.11.2026 those two steps read "Nicht erforderlich".
Checked by running the changed loop in node with stubs for a source run, an
open and a merged mapping revision.
"""
import re
from pathlib import Path

from platform_admin import release_flow

INDEX = Path(release_flow.__file__).parent / "static" / "index.html"


def _publication_body():
    html = INDEX.read_text(encoding="utf-8")
    return re.search(r"function renderRequestPublication\(revision\)\{(.*?)\n\}\n", html, re.S).group(1)


def test_git_steps_depend_on_the_resource():
    body = _publication_body()
    assert "const gitStep=['mapping','settings'].includes(revision.resource);" in body
    assert "['Pull Request',gitStep?" in body and "['Git-Merge',gitStep?" in body
    assert "'Nicht erforderlich'" in body


def test_the_rule_matches_the_server():
    """The UI repeats requires_git's resource test; a new Git resource there needs it here."""
    source = Path(release_flow.__file__).read_text(encoding="utf-8")
    assert 'revision["resource"] in {"mapping", "settings"}' in source


def test_a_gate_approval_is_named_and_translated():
    html = INDEX.read_text(encoding="utf-8")
    assert "revision.reviewer==='quality-gate (automatic)'" in _publication_body()
    for german in ("'Nicht erforderlich':", "'Abgeschlossen · Qualitätstor':"):
        assert german in html, german
    assert '.publication-flow li[data-done="skip"]' in html
