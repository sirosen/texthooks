set lazy

version := `uvx mddj read version`
git_remote_name := `git rev-parse --abbrev-ref @{push} | cut -d '/' -f1`

# show help
default:
    @just --list

# setup a project-level virtualenv + pre-commit hooks
install:
    python -m venv --upgrade-deps .venv
    .venv/bin/pip install -e .
    prek install --install-hooks

# run a command provided by the package
run command *FLAGS:
    .venv/bin/{{command}} {{FLAGS}}

# run linters tools
lint:
    prek run -a
    nox -t typing

# run primary testsuite
test *FLAGS:
    nox -t test {{FLAGS}}

# run all of the standard tests (in parallel)
verify:
    nox -j auto -t verify

# tag and publish a release
release:
    git tag -a "{{version}}" -m "v{{version}}"
    git push {{git_remote_name}} refs/tags/{{version}}
    nox -s publish

# cleanup caches and ephemeral files
clean:
    rm -rf dist *.egg-info .nox .venv
    find . -type d -name '__pycache__' -exec rm -r {} +
