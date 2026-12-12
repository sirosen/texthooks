import glob
import shutil

import nox

nox.options.reuse_existing_virtualenvs = True
nox.options.default_venv_backend = "uv|virtualenv"

PYPROJECT = nox.project.load_toml("pyproject.toml")
PYTHONS = nox.project.python_versions(PYPROJECT)
MAX_PYTHON = max(PYTHONS)  # lexical sort applied via 'max' works
MIN_PYTHON = min(PYTHONS)


@nox.session(
    python=PYTHONS, requires=["covclean"], allow_parallel=True, tags=["verify"]
)
def test(session):
    """Run tests."""
    session.install(*nox.project.dependency_groups(PYPROJECT, "test"))
    session.install("-e.")
    session.run("coverage", "run", "-m", "pytest")
    env = {}
    if session.parallel:
        env.update({"PYTEST_XDIST_AUTO_NUM_WORKERS": "0"})
    session.run("coverage", "run", "-m", "pytest", "-v", *session.posargs, env=env)


@nox.session(python=MAX_PYTHON)
def covclean(session):
    """Cleanup coverage data."""
    session.install(*nox.project.dependency_groups(PYPROJECT, "coverage"))
    session.run("coverage", "erase")


@nox.session(python=MAX_PYTHON, requires=["test"])
def covcombine(session: nox.Session) -> None:
    """Combine coverage data."""
    session.install(*nox.project.dependency_groups(PYPROJECT, "coverage"))
    session.run("coverage", "combine", *session.posargs)


@nox.session(python=MAX_PYTHON, requires=["covcombine"], tags=["verify"])
def covreport(session: nox.Session) -> None:
    """Create coverage HTML and text reports."""
    session.install(*nox.project.dependency_groups(PYPROJECT, "coverage"))
    session.run("coverage", "html", "--fail-under=0", *session.posargs)
    session.run("coverage", "report", *session.posargs)


@nox.session(
    python=(MAX_PYTHON, MIN_PYTHON), default=False, tags=["lint", "verify", "typing"]
)
def mypy(session: nox.Session) -> None:
    """Run mypy type checking."""
    session.install("mypy")
    session.install("-e.")
    session.run("mypy", "src/", *session.posargs)


@nox.session(python=MAX_PYTHON, default=False, tags=["verify", "checkdist"])
def checkdists(session: nox.Session) -> None:
    """Check distribution data."""
    session.install("check-sdist", *nox.project.dependency_groups(PYPROJECT, "publish"))
    session.run("check-sdist", "--inject-junk")
    shutil.rmtree("dist", ignore_errors=True)
    session.run("python", "-m", "build")
    session.run("twine", "check", *glob.glob("dist/*"))


@nox.session(python=MAX_PYTHON, default=False)
def publish(session: nox.Session) -> None:
    """Publish a release."""
    session.install(*nox.project.dependency_groups(PYPROJECT, "publish"))
    shutil.rmtree("dist", ignore_errors=True)
    session.run("python", "-m", "build")
    session.run("twine", "upload", *glob.glob("dist/*"))
