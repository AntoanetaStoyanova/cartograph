from pathlib import Path

import pytest
from invoke import Exit, MockContext, Result, UnexpectedExit

from tasks import _bumps_version, _touches_code, _touches_dbt, finish

MYPY = "uv run mypy src/cartograph"
FAST_TESTS = 'uv run pytest -m "not dbt"'
DBT_CHECKS = [
    MYPY,
    "uv run pytest",
    "uv run dbt build --exclude tag:donnees_reelles"
    " --vars '{snapshot_dir: dbt/sample/snapshots}'"
    " --project-dir dbt --profiles-dir dbt",
]
CHECKS = [MYPY, FAST_TESTS]
SKIPPED = [
    "uv run pre-commit run --all-files",
    "uv run okflint validate --manifest okf-base.yaml",
]
PUSH = "git push -u origin HEAD"
PR_VIEW = "gh pr view --json url --jq .url"
PR_CREATE = "gh pr create --base develop --fill"
PR_URL = "https://github.com/AntoanetaStoyanova/cartograph/pull/13"
DIFF = "git diff --name-only -z origin/develop...HEAD"
LOG = "git log --format=%s origin/develop..HEAD"
LS_FILES = "git ls-files -z"


@pytest.fixture(autouse=True)
def _cwd(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / ".clean").write_text(".coverage\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)


def _context(
    branch: str = "feature/ci-01",
    status: str = "",
    pr_url: str = "",
    changed: str = "docs/index.md\0",
    subjects: str = "docs: guide\n",
) -> MockContext:
    results = {cmd: Result() for cmd in [*CHECKS, *DBT_CHECKS, PUSH, PR_CREATE]}
    results["git branch --show-current"] = Result(f"{branch}\n")
    results["git status --porcelain"] = Result(status)
    results[DIFF] = Result(changed)
    results[LOG] = Result(subjects)
    results[LS_FILES] = Result(".clean\0")
    results[PR_VIEW] = Result(f"{pr_url}\n") if pr_url else Result(exited=1)
    return MockContext(run=results)


def _commands(c: MockContext) -> list[str]:
    return [call.args[0] for call in c.run.call_args_list]


def _fail_on(c: MockContext, command: str) -> MockContext:
    inner = c.run

    def run(cmd: str, **kwargs: object) -> Result:
        if cmd == command:
            raise UnexpectedExit(Result(command=cmd, exited=1))
        return inner(cmd, **kwargs)

    c.run = run
    return inner


def _ran(inner: MockContext) -> list[str]:
    return [call.args[0] for call in inner.call_args_list]


@pytest.mark.parametrize("failing", [MYPY, FAST_TESTS])
def test_finish_stops_when_a_check_fails(failing: str) -> None:
    c = _context()
    inner = _fail_on(c, failing)
    with pytest.raises(UnexpectedExit):
        finish(c)
    assert PUSH not in _ran(inner)


def test_finish_does_not_open_pr_when_push_fails() -> None:
    c = _context()
    inner = _fail_on(c, PUSH)
    with pytest.raises(UnexpectedExit):
        finish(c)
    assert PR_CREATE not in _ran(inner)


def test_finish_checks_pushes_then_opens_pr() -> None:
    c = _context()
    finish(c)
    assert _commands(c) == [
        "git branch --show-current",
        "git status --porcelain",
        DIFF,
        *CHECKS,
        PUSH,
        PR_VIEW,
        PR_CREATE,
        LS_FILES,
    ]


def test_finish_skips_lint_okflint_and_dbt_outside_dbt() -> None:
    c = _context(changed="src/cartograph/bin/a.py\0", subjects="feat: a\n")
    finish(c)
    commands = _commands(c)
    start = commands.index(MYPY)
    assert commands[start : start + 3] == [*CHECKS, PUSH]
    assert not set(SKIPPED + DBT_CHECKS[1:]) & set(commands)


@pytest.mark.parametrize(
    "changed",
    [
        "dbt/models/marts/dim_card.sql\0",
        "src/cartograph/orchestration/assets.py\0",
        "docs/a b.md\0dbt/models/a b.sql\0",
    ],
)
def test_finish_runs_dbt_checks_when_branch_touches_dbt(changed: str) -> None:
    c = _context(changed=changed, subjects="fix: a\n")
    finish(c)
    commands = _commands(c)
    start = commands.index(MYPY)
    assert commands[start : start + 4] == [*DBT_CHECKS, PUSH]
    assert FAST_TESTS not in commands


def test_finish_cleans_generated_files(tmp_path: Path) -> None:
    (tmp_path / ".coverage").write_text("x", encoding="utf-8")
    finish(_context(pr_url=PR_URL))
    assert not (tmp_path / ".coverage").exists()


def test_finish_shows_existing_pr(capsys: pytest.CaptureFixture[str]) -> None:
    c = _context(pr_url=PR_URL)
    finish(c)
    assert PR_CREATE not in _commands(c)
    assert PR_URL in capsys.readouterr().out


@pytest.mark.parametrize("branch", ["develop", "main", "ci-01"])
def test_finish_refuses_non_feature_branch(branch: str) -> None:
    c = _context(branch=branch)
    with pytest.raises(Exit, match="feature/"):
        finish(c)
    assert _commands(c) == ["git branch --show-current"]


def test_finish_refuses_dirty_tree() -> None:
    c = _context(status=" M tasks/__init__.py\n")
    with pytest.raises(Exit, match="propre"):
        finish(c)
    assert PUSH not in _commands(c)


def _answer(monkeypatch: pytest.MonkeyPatch, answer: str) -> list[str]:
    prompts: list[str] = []

    def fake_input(prompt: str) -> str:
        prompts.append(prompt)
        return answer

    monkeypatch.setattr("builtins.input", fake_input)
    return prompts


@pytest.mark.parametrize("answer", ["n", "", "N"])
def test_finish_stops_on_code_without_version_bump(
    monkeypatch: pytest.MonkeyPatch, answer: str
) -> None:
    prompts = _answer(monkeypatch, answer)
    c = _context(changed="dbt/models/mart.sql\0", subjects="docs: modèle\n")
    with pytest.raises(Exit, match="Aucun push"):
        finish(c)
    assert len(prompts) == 1
    assert PUSH not in _commands(c)
    assert MYPY not in _commands(c)


def test_finish_continues_after_confirmation(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _answer(monkeypatch, "o")
    c = _context(changed="src/cartograph/a.py\0", subjects="docs: un\nchore: deux\n")
    finish(c)
    assert PUSH in _commands(c)
    out = capsys.readouterr().out
    assert "docs: un" in out and "chore: deux" in out


def test_finish_does_not_ask_with_feat(monkeypatch: pytest.MonkeyPatch) -> None:
    prompts = _answer(monkeypatch, "n")
    c = _context(changed="tasks/__init__.py\0", subjects="docs: a\nfeat: b\n")
    finish(c)
    assert prompts == []
    assert PUSH in _commands(c)


def test_finish_does_not_ask_for_docs_only(monkeypatch: pytest.MonkeyPatch) -> None:
    prompts = _answer(monkeypatch, "n")
    c = _context()
    finish(c)
    assert prompts == []
    assert LOG not in _commands(c)


@pytest.mark.parametrize(
    ("subject", "expected"),
    [
        ("feat: x", True),
        ("fix(collect): x", True),
        ("feat(dbt)!: x", True),
        ("refactor!: x", True),
        ("perf: x", True),
        ("docs: x", False),
        ("chore(journal): x", False),
        ("feature: x", False),
        ("Merge branch 'develop'", False),
    ],
)
def test_bumps_version(subject: str, expected: bool) -> None:
    assert _bumps_version([subject]) is expected


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("src/cartograph/a.py", True),
        ("tasks/__init__.py", True),
        ("dbt/models/mart/x.sql", True),
        ("dbt/macros/m.sql", True),
        ("dbt/sample/snapshots/x.parquet", False),
        ("tests/test_a.py", False),
        ("CONTRIBUTING.md", False),
    ],
)
def test_touches_code(path: str, expected: bool) -> None:
    assert _touches_code([path]) is expected


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("dbt/models/mart/x.sql", True),
        ("dbt/sample/snapshots/x.parquet", True),
        ("src/cartograph/orchestration/assets.py", True),
        ("src/cartograph/dbt_project.py", True),
        ("tests/test_dbt_price_product.py", True),
        ("tests/test_orchestration_run.py", True),
        ("uv.lock", True),
        ("src/cartograph/bin/rarity_pr.py", False),
        ("tests/test_tasks_finish.py", False),
        ("docs/index.md", False),
    ],
)
def test_touches_dbt(path: str, expected: bool) -> None:
    assert _touches_dbt([path]) is expected
