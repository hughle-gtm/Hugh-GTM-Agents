"""Keep the docs honest: valid skills, working links, a current bundle, and nothing real in the sample data."""
import importlib.util
import re
import subprocess
import sys

import pytest

from gtm_agents import data

yaml = pytest.importorskip("yaml")
ROOT = data.ROOT
SKILLS = sorted((ROOT / "skills").glob("*/SKILL.md"))
AGENTS = sorted((ROOT / "agents").glob("*.md"))


def frontmatter(path):
    return yaml.safe_load(path.read_text().split("---\n")[1])


@pytest.mark.parametrize("path", SKILLS, ids=lambda p: p.parent.name)
def test_skill_follows_the_agent_skills_spec(path):
    meta = frontmatter(path)
    assert meta["name"] == path.parent.name
    assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", meta["name"]) and len(meta["name"]) <= 64
    assert 0 < len(meta["description"]) <= 1024
    assert len(path.read_text().splitlines()) < 500


@pytest.mark.parametrize("path", AGENTS, ids=lambda p: p.stem)
def test_agent_uses_skills_that_exist(path):
    meta = frontmatter(path)
    assert meta["name"] == path.stem and meta["description"]
    assert set(meta["skills"]) <= {p.parent.name for p in SKILLS}


def test_relative_links_work():
    broken = []
    for path in [p for p in ROOT.rglob("*.md") if ".claude" not in p.parts and "out" not in p.parts] + [ROOT / "llms.txt"]:
        for link in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", path.read_text()):
            if not link.startswith("http") and not (path.parent / link).exists():
                broken.append(f"{path.relative_to(ROOT)}: {link}")
    assert not broken


def test_bundle_is_current():
    spec = importlib.util.spec_from_file_location("bundle", ROOT / "scripts" / "build_bundle.py")
    bundle = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bundle)
    assert (ROOT / "llms-full.txt").read_text() == bundle.build(), "run python3 scripts/build_bundle.py"


def test_sample_data_uses_reserved_domains_and_ips():
    assert all(a["domain"].endswith(".example") for a in data.rows("accounts"))
    assert all(c["email"].endswith(".example") for c in data.rows("contacts"))
    assert all(r["ip"].startswith(("192.0.2.", "198.51.100.", "203.0.113.")) for r in data.rows("events"))


def test_demo_runs_and_example_brief_is_current(tmp_path):
    env = {"GTM_OUT_DIR": str(tmp_path), "PATH": "/usr/bin:/bin"}
    subprocess.run([sys.executable, "-m", "gtm_agents", "demo"], cwd=ROOT, env=env, check=True, capture_output=True)
    assert (tmp_path / "daily_brief.md").read_text() == (ROOT / "examples" / "daily_brief.md").read_text()


def test_approve_refuses_without_a_terminal():
    done = subprocess.run([sys.executable, "-m", "gtm_agents", "approve", "x", "--by", "Agent"], cwd=ROOT,
                          stdin=subprocess.DEVNULL, capture_output=True, text=True)
    assert done.returncode != 0 and "person" in done.stderr
