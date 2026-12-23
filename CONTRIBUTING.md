# Contributing

```bash
git clone https://github.com/FYoranda/fauzii-coding-agent
cd fauzii-coding-agent
python3 -m unittest discover -s tests -v
```

Rules:

- Pure Python, no runtime dependencies. Python 3.10+.
- Every change ships with a test. Tool-boundary changes (path confinement,
  command allowlist, redaction) need a failing-then-passing test.
- Smallest change that solves the problem; no unrelated refactors.
- Never commit secrets. Transcripts and `.env` files stay out of git.
