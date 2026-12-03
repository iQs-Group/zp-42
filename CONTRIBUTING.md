# Contributing to ZP42

Thank you for helping build ZP42 (Zeroth Protocol 42), invented by **Naquib Hatami**.

## Ground rules

- ZP42 is **defensive and governance-first**. Contributions must keep every
  operation inside its authorised lane (A / B / C), subject to the rules of
  engagement, audit logging, and human gates. Changes that weaken a safety
  boundary will be rejected.
- Only models on the compliance allowlist may be referenced
  (see `compliance/` and `docs/09-compliance-allowlists.md`).
- Keep code and docs in agreement. If you change behavior, update the matching
  document under `docs/` in the same pull request.

## Good places to start

Look for issues labelled
[`good first issue`](https://github.com/iQs-Group/zp-42/labels/good%20first%20issue) and
[`help wanted`](https://github.com/iQs-Group/zp-42/labels/help%20wanted).
Comment on an issue before starting so work is not duplicated.

## Developer setup

```bash
python -m venv .venv && . .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
python -m compileall .
python -m pytest -q
python scripts/scan_prohibited_terms.py --root .
```

## Pull requests

1. Fork and branch from `main`.
2. Add or update tests for any behavior change.
3. Make sure tests and the prohibited-terms scan pass.
4. Describe the change and link the issue it closes.

## Security

Never report vulnerabilities in a public issue. See [`SECURITY.md`](SECURITY.md).

## License

By contributing, you agree your contributions are licensed under the
[MIT License](LICENSE).
