# Iniciativa Digital

## Pull request validation

Before opening or updating a pull request, run the existing repository verifier:

```sh
python3 scripts/verify_web.py
```

The command prints `OK` when the public-site checks pass and returns a nonzero status if it finds a verification failure.
