# Contributing

Bug reports and pull requests are welcome, in English or German. For larger changes, please open an issue first.

```
git clone https://github.com/ocenox/hih-spec.git
cd hih-spec
python3 -m venv .venv && .venv/bin/pip install -r tools/requirements.txt
.venv/bin/python tools/check.py
```

- **Every change of a rule** needs a conformance case under `conformance/` and a new version in `docs/changelog.md`. Kit and server implement the rules; they never define their own.
- **The book chapter** under `docs/source/` is a copy and is not edited here.
- Code, messages and identifiers are in English. Documentation exists in English and German; if you change one, change the other too, or say in the pull request that the translation is missing.
- Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/).

By contributing you agree that your contribution is published under the license of this repository (MIT, see `LICENSE`).
