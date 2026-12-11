from collections.abc import Sequence
from pathlib import Path

import pytest

from cartograph.bin import release_pr
from cartograph.bin.release_pr import (
    ahead_subjects,
    clean_subject,
    main,
    pr_body,
    propose,
)

PR_URL = "https://github.com/o/r/pull/9"
OTHER_URL = "https://github.com/o/r/pull/4"


class FakeGitHub:
    """Remplace ``gh`` : enregistre les appels et répond comme GitHub."""

    def __init__(
        self, commits: str = "fix(dbt): rareté rare_shining\n", open_pr=""
    ) -> None:
        self.calls: list[Sequence[str]] = []
        self.commits = commits
        self.open_pr = open_pr

    def __call__(self, args: Sequence[str]) -> str:
        self.calls.append(args)
        if args[0] == "pr":
            return self.open_pr
        if "compare" in args[1]:
            return self.commits
        return PR_URL + "\n"

    def fields(self) -> dict[str, str]:
        found = {}
        for call in self.calls:
            for flag, value in zip(call, call[1:], strict=False):
                if flag == "-f":
                    key, _, text = value.partition("=")
                    found[key] = text
        return found


def test_ahead_subjects_lists_commit_titles() -> None:
    github = FakeGitHub(commits="fix: a\n\nchore: b\n")
    assert ahead_subjects(github, "o/r") == ["fix: a", "chore: b"]
    assert "compare/main...develop" in github.calls[0][1]
    assert "--paginate" in github.calls[0]


@pytest.mark.regle("R-QUA-12")
def test_propose_opens_the_pr_develop_to_main_and_never_merges() -> None:
    github = FakeGitHub()
    assert propose("o/r", github) == f"PR ouverte : {PR_URL}"
    fields = github.fields()
    assert (fields["head"], fields["base"]) == ("develop", "main")
    assert "relis la liste" in fields["body"]
    assert "    fix(dbt): rareté rare_shining" in fields["body"]
    assert not any("merge" in " ".join(call[:2]) for call in github.calls)


@pytest.mark.regle("R-QUA-12")
def test_open_pr_is_reused_not_duplicated() -> None:
    github = FakeGitHub(open_pr=OTHER_URL + "\n")
    assert propose("o/r", github) == f"PR déjà ouverte : {OTHER_URL}"
    assert "title" not in github.fields()


def test_nothing_to_publish_opens_no_pr() -> None:
    github = FakeGitHub(commits="")
    assert propose("o/r", github).startswith("Rien à publier")
    assert len(github.calls) == 1


def test_hostile_subject_cannot_mention_or_leave_the_code_block() -> None:
    cleaned = clean_subject("fix: @evil\x00\n```\r\n# titre " + "x" * 200)
    assert "@evil" not in cleaned
    assert "\n" not in cleaned
    assert len(cleaned) <= 120
    body = pr_body(["feat: a", "fix: @evil\n```"])
    assert all(
        line.startswith("    ") for line in body.splitlines()[-2:] if line.strip()
    )


def test_body_caps_the_list_and_counts_every_commit() -> None:
    body = pr_body([f"fix: {n}" for n in range(60)])
    assert "(60 commits)" in body
    assert "+ 10 commits plus anciens" in body
    assert body.count("    fix: ") == 50


def test_main_writes_the_summary_and_fails_when_github_refuses(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    summary = tmp_path / "summary.md"
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary))
    monkeypatch.setattr(release_pr, "setup_logging", lambda *a, **k: None)
    monkeypatch.setattr(release_pr, "gh", FakeGitHub())
    assert main(["--repo", "o/r"]) == 0
    assert PR_URL in summary.read_text()

    def refuse(args: Sequence[str]) -> str:
        raise RuntimeError("gh api : refusé")

    monkeypatch.setattr(release_pr, "gh", refuse)
    assert main(["--repo", "o/r"]) == 1
