# Live test

A real end-to-end run against a live OpenAI-compatible endpoint
(DeepSeek V4.1 Flash 1214), 23 December 2026. The workspace contained one
file with a deliberate bug:

```python
# calc.py
def add(a, b):
    return a - b
```

Task given to the agent:

> calc.py has a bug: add() subtracts instead of adding. Fix it with
> patch_file, then run a python3 check that add(2,3)==5 and report the
> real output.

Result: the agent patched the file, ran the check itself, and reported
the real output (`exit=0`, `add(2,3) = 5`, `PASS`), separating verified
facts from assumptions and noting no broader test suite existed. The
patched file on disk afterwards:

```python
def add(a, b):
    return a + b
```

Reproduce the offline version without an API key:

```bash
python3 examples/demo.py
```
