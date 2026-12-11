import base64
import json
from collections.abc import Sequence
from pathlib import Path

import duckdb
import pytest

from cartograph.bin import rarity_pr
from cartograph.bin.rarity_pr import (
    add_to_seed,
    branch_name,
    csv_line,
    is_safe,
    main,
    md_code,
    propose,
    rarity_code,
)

SEED = "rarity,rarity_code,rarity_level\nCommon,common,1\nRare,rare,3\n"
PR_URL = "https://github.com/o/r/pull/7"
OTHER_URL = "https://github.com/o/r/pull/3"
RELEASE_URL = "https://github.com/o/r/pull/9"
NO_CANDIDATE = (
    "[]::struct(rarity_code varchar, nb_cartes bigint, rarity_level integer)[]"
)


@pytest.fixture
def database(tmp_path: Path) -> Path:
    path = tmp_path / "cartograph.duckdb"
    with duckdb.connect(path) as con:
        con.execute(
            "create table int_rarity_unmapped as select * from (values"
            " ('Rare Shining', 'rarete_absente_du_seed', 9::bigint,"
            " ['sm3p']::varchar[], ['en', 'fr']::varchar[], null::varchar,"
            f" {NO_CANDIDATE}, 5, 'shining')"
            ") t (rarity, motif, nb_cartes, set_ids, langues, code_suggere,"
            " codes_candidats, niveau_suggere, regle_niveau)"
        )
        con.execute(
            "create table rarity_levels as select * from (values"
            " ('Common', 'common', 1), ('Rare', 'rare', 3),"
            " ('Couronne', 'pocket', null)"
            ") t (rarity, rarity_code, rarity_level)"
        )
        con.execute(
            "create table dim_card as select * from (values"
            " ('sm3p', 'Rare', 'rare', 3, true), ('sm3p', 'Common', 'common', 1, true),"
            " ('sm3p', 'Rare Shining', null, null, false),"
            " ('xy1', 'Ultra Rare', 'ultra_rare', 6, true)"
            ") t (set_id, rarity, rarity_code, rarity_level, is_rarity_mapped)"
        )
    return path


class FakeGitHub:
    """Remplace ``gh`` : enregistre les appels et répond comme GitHub."""

    def __init__(
        self,
        open_pr: str = "",
        branch: bool = False,
        seed: str = SEED,
        release_pr: str = "",
    ) -> None:
        self.calls: list[Sequence[str]] = []
        self.open_pr = open_pr
        self.branch = branch
        self.seed_content = seed
        self.release_pr = release_pr

    def __call__(self, args: Sequence[str]) -> str:
        self.calls.append(args)
        if args[0] == "pr":
            return self.release_pr if "--base" in args else self.open_pr
        path = args[1] if not args[1].startswith("-") else args[3]
        if "/git/ref/heads/rarity/" in path and not self.branch:
            raise RuntimeError("gh api : HTTP 404 Not Found")
        if path.endswith("/git/ref/heads/develop"):
            return "abc123\n"
        if "/contents/" in path and "-X" not in args:
            encoded = base64.b64encode(self.seed_content.encode()).decode()
            return json.dumps({"sha": "filesha", "content": encoded})
        if args[-2:] == ["--jq", ".html_url"]:
            return PR_URL + "\n"
        return ""

    def fields(self) -> dict[str, str]:
        found = {}
        for call in self.calls:
            for flag, value in zip(call, call[1:], strict=False):
                if flag == "-f":
                    key, _, text = value.partition("=")
                    found[key] = text
        return found

    def seed(self) -> str:
        return base64.b64decode(self.fields()["content"]).decode()


def test_rarity_code_is_snake_case() -> None:
    assert rarity_code("Rare Shining") == "rare_shining"
    assert rarity_code("  Ultra-Rare (V) ") == "ultra_rare_v"
    assert rarity_code("レア") == ""


def test_branch_name_never_empty() -> None:
    assert branch_name("Rare Shining") == "rarity/rare_shining"
    assert len(branch_name("レア")) > len("rarity/")


def test_csv_line_is_escaped() -> None:
    assert (
        csv_line("Rare Shining", "rare_shining", None) == "Rare Shining,rare_shining,"
    )
    assert csv_line('A, "B"', "a_b", 5) == '"A, ""B""",a_b,5'


@pytest.mark.regle("R-RAR-05")
def test_add_to_seed_refuses_a_name_already_present() -> None:
    with pytest.raises(ValueError, match="déjà"):
        add_to_seed(SEED, "Rare,rare,3", "Rare")


def test_add_to_seed_keeps_order_and_ends_with_newline() -> None:
    added = add_to_seed(SEED, "Rare Shining,rare_shining,", "Rare Shining")
    assert added.endswith("Rare,rare,3\nRare Shining,rare_shining,\n")
    assert add_to_seed(SEED, "Chrome,chrome,", "Chrome").splitlines()[1] == (
        "Chrome,chrome,"
    )


@pytest.mark.parametrize("name", ["", "  ", "a\nb", "a\x00b", "a b", "x" * 101])
def test_unsafe_names_are_refused(name: str) -> None:
    assert not is_safe(name)


def test_md_code_cannot_be_escaped_by_the_content() -> None:
    assert md_code("a`b``c") == "``` a`b``c ```"
    assert md_code("a|b") == "` a\\|b `"


@pytest.mark.regle("R-RAR-05")
def test_propose_opens_one_pr_without_price_and_never_merges(database: Path) -> None:
    github = FakeGitHub()
    summary = propose(database, "o/r", github)
    assert summary == [f"- ` Rare Shining ` : {PR_URL}"]
    fields = github.fields()
    assert fields["base"] == "develop"
    assert fields["head"] == "rarity/rare_shining"
    assert "Rare Shining,rare_shining,5" in github.seed().splitlines()
    assert "Ultra Rare" not in fields["body"]
    assert "| ` Rare ` | ` rare ` | 3 |" in fields["body"]
    assert "prix" not in fields["body"].lower()
    assert fields["message"] == "fix(dbt): rareté rare_shining"
    assert fields["title"].startswith("fix(dbt): ")
    assert "règle du mot-clé ` shining `" in fields["body"]
    assert "fusionne-la le jour même puis relance `Qualité`" in fields["body"]
    assert "inv release" not in fields["body"]
    assert "à la main" not in fields["body"]
    assert not any("merge" in " ".join(call) for call in github.calls)


def _suggest(database: Path, sql: str) -> None:
    with duckdb.connect(database) as con:
        con.execute(f"update int_rarity_unmapped set {sql}")


@pytest.mark.regle("R-RAR-05")
def test_translation_takes_code_and_level_from_dbt(database: Path) -> None:
    _suggest(
        database,
        "rarity = 'Magnifique rare', code_suggere = 'secret_rare', niveau_suggere = 8,"
        " regle_niveau = 'traduction', codes_candidats ="
        " [{'rarity_code': 'secret_rare', 'nb_cartes': 602, 'rarity_level': 8}]",
    )
    github = FakeGitHub()
    propose(database, "o/r", github)
    assert "Magnifique rare,secret_rare,8" in github.seed().splitlines()
    assert github.fields()["head"] == "rarity/magnifique_rare"
    body = github.fields()["body"]
    assert "repris de la traduction" in body
    assert "` secret_rare ` dans une autre langue (602 cartes)" in body


@pytest.mark.regle("R-RAR-05")
def test_ambiguity_lists_candidates_and_leaves_the_level_empty(
    database: Path,
) -> None:
    _suggest(
        database,
        "rarity = 'Nouvelle', niveau_suggere = null, regle_niveau = 'ambiguite',"
        " codes_candidats = ["
        "{'rarity_code': 'ultra_rare', 'nb_cartes': 2, 'rarity_level': 6},"
        " {'rarity_code': 'secret_rare', 'nb_cartes': 1, 'rarity_level': 8}]",
    )
    github = FakeGitHub()
    propose(database, "o/r", github)
    assert "Nouvelle,nouvelle," in github.seed().splitlines()
    body = github.fields()["body"]
    assert "niveau laissé vide exprès" in body
    assert "| ` ultra_rare ` | 2 | 6 |\n| ` secret_rare ` | 1 | 8 |" in body


def test_no_rule_leaves_the_level_empty(database: Path) -> None:
    _suggest(database, "niveau_suggere = null, regle_niveau = 'aucune_regle'")
    github = FakeGitHub()
    propose(database, "o/r", github)
    assert "Rare Shining,rare_shining," in github.seed().splitlines()
    assert "Aucune règle de `rarity_level_rules`" in github.fields()["body"]


@pytest.mark.regle("R-RAR-05")
@pytest.mark.parametrize(
    ("release_pr", "expected"),
    [
        (RELEASE_URL, f"déjà dans develop, en attente de main : {RELEASE_URL}"),
        ("", "déjà dans develop, aucune PR vers main ouverte"),
    ],
)
def test_name_already_in_develop_opens_no_rarity_pr(
    database: Path, release_pr: str, expected: str
) -> None:
    github = FakeGitHub(
        seed=SEED + "Rare Shining,rare_shining,5\n", release_pr=release_pr
    )
    summary = propose(database, "o/r", github)
    assert len(summary) == 1
    assert summary[0].startswith(f"- ` Rare Shining ` : {expected}")
    assert not any(call[:3] == ["api", "-X", "POST"] for call in github.calls)
    assert not any("PUT" in call for call in github.calls)


def test_main_returns_zero_when_name_already_in_develop(
    database: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    github = FakeGitHub(seed=SEED + "Rare Shining,rare_shining,5\n")
    monkeypatch.setattr(rarity_pr, "gh", github)
    monkeypatch.setattr(rarity_pr, "setup_logging", lambda *a, **k: None)
    assert main(["--database", str(database), "--repo", "o/r"]) == 0


@pytest.mark.regle("R-RAR-05")
def test_open_pr_is_reused_not_duplicated(database: Path) -> None:
    github = FakeGitHub(open_pr=OTHER_URL + "\n")
    summary = propose(database, "o/r", github)
    assert summary == [f"- ` Rare Shining ` : {OTHER_URL}"]
    assert len(github.calls) == 1


def test_existing_branch_without_pr_only_opens_the_pr(database: Path) -> None:
    github = FakeGitHub(branch=True)
    propose(database, "o/r", github)
    assert "content" not in github.fields()
    assert github.fields()["head"] == "rarity/rare_shining"


def test_unusable_name_is_skipped_without_echoing_it(database: Path) -> None:
    with duckdb.connect(database) as con:
        con.execute("update int_rarity_unmapped set rarity = E'x\\n@evil'")
    github = FakeGitHub()
    summary = propose(database, "o/r", github)
    assert summary == ["- Une rareté au nom inutilisable (9 cartes)."]
    assert github.calls == []


def test_hostile_name_stays_in_values_never_in_the_branch(database: Path) -> None:
    hostile = "`$(touch x)` | @evil [a](http://x)"
    with duckdb.connect(database) as con:
        con.execute("update int_rarity_unmapped set rarity = ?", [hostile])
    github = FakeGitHub()
    propose(database, "o/r", github)
    body = github.fields()["body"]
    assert "`` `$(touch x)` \\| @evil [a](http://x) ``" in body
    assert github.fields()["head"] == "rarity/touch_x_evil_a_http_x"
    assert github.fields()["ref"] == "refs/heads/rarity/touch_x_evil_a_http_x"


def test_main_writes_the_summary_and_nothing_when_all_mapped(
    database: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    summary = tmp_path / "summary.md"
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary))
    monkeypatch.setattr(rarity_pr, "gh", FakeGitHub(open_pr=PR_URL))
    monkeypatch.setattr(rarity_pr, "setup_logging", lambda *a, **k: None)
    assert main(["--database", str(database), "--repo", "o/r"]) == 0
    assert PR_URL in summary.read_text()
    with duckdb.connect(database) as con:
        con.execute("delete from int_rarity_unmapped")
    summary.unlink()
    assert main(["--database", str(database), "--repo", "o/r"]) == 0
    assert not summary.exists()


def test_main_fails_when_github_refuses(
    database: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def refuse(args: Sequence[str]) -> str:
        raise RuntimeError("gh pr : refusé")

    monkeypatch.setattr(rarity_pr, "gh", refuse)
    monkeypatch.setattr(rarity_pr, "setup_logging", lambda *a, **k: None)
    assert main(["--database", str(database)]) == 1


class FailingPut(FakeGitHub):
    def __call__(self, args: Sequence[str]) -> str:
        if "PUT" in args:
            self.calls.append(args)
            raise RuntimeError("gh api : HTTP 502")
        return super().__call__(args)


def test_failed_seed_push_deletes_the_empty_branch(database: Path) -> None:
    github = FailingPut()
    with pytest.raises(RuntimeError, match="502"):
        propose(database, "o/r", github)
    last = github.calls[-1]
    assert list(last[:3]) == ["api", "-X", "DELETE"]
    assert last[3] == "repos/o/r/git/refs/heads/rarity/rare_shining"
    assert not any("pulls" in " ".join(call) for call in github.calls)
