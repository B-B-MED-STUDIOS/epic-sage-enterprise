# Contributing to Riskless

Thank you for investing time in improving Riskless. Please read these guidelines before opening a PR.

## Development Setup

```bash
git clone https://github.com/B-B-MED-STUDIOS/riskless-mvp.git
cd riskless-mvp
cp .env.example .env        # set JWT_SECRET
docker-compose up --build
# wait ~10s then:
bash seed/seed.sh
```

Open http://localhost:3000.

## Branch Naming

| Type | Pattern |
|---|---|
| Feature | `feat/<short-description>` |
| Fix | `fix/<short-description>` |
| Chore | `chore/<short-description>` |

## Commit Style

Follow [Conventional Commits](https://www.conventionalcommits.org): `feat:`, `fix:`, `docs:`, `chore:`, `test:`.

## Pull Requests

- Keep PRs focused; one concern per PR.
- All CI checks must pass before merge.
- Request review from a maintainer.

## Sensitive Data

Never commit secrets, credentials, or real user data. See `SECURITY.md`.
