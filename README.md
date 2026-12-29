# LeetCode Bot Backend

Django REST Framework backend powering [leetcode_bot_deluxe](https://github.com/madrigals1/leetcode_bot_deluxe). It fetches and caches LeetCode user statistics via LeetCode's GraphQL API, manages per-channel leaderboards, tracks Telegram-to-LeetCode user links, records daily progress snapshots, and runs scheduled background sync jobs.

## Features

- **LeetCode Profile Sync:** Fetches solved counts, weighted cumulative ratings (`solved_cml`), avatars, and profile data via LeetCode GraphQL.
- **Channel Leaderboards & Tracking:** Manage users per chat channel (`chat_id`), link Telegram users to LeetCode accounts (`/track`), query personal rankings (`/rank`), and view period statistics (`/statistics`).
- **Scheduled Background Jobs:** Periodic user refreshes, daily statistics snapshots, and optional contest sync/notifications powered by `django-apscheduler`.
- **JWT Authentication & Admin Endpoints:** Token-based API authentication (`djangorestframework-simplejwt`) with admin status inspection and manual user force-refresh endpoints.
- **Observability:** Health check endpoints (`/health/`, `/api/health/`, `/api/v1/health/auth/`) and optional Sentry integration.

## Tech Stack

- **Runtime:** Python 3.14, Django 6, Django REST Framework
- **Database:** PostgreSQL
- **Scheduler:** APScheduler (`django-apscheduler`)
- **Deployment:** Gunicorn, Docker & Docker Compose, Pipenv

## Getting Started

### Prerequisites

- [Docker](https://www.docker.com/) & Docker Compose **or** Python 3.14 with [Pipenv](https://pipenv.pypa.io/)
- PostgreSQL

### 1. Configure Environment Variables

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

Key settings in `.env`:

| Variable | Description |
| --- | --- |
| `DJANGO_SECRET_KEY` | Secret key used by Django and JWT signing (change from default) |
| `DEBUG` | Enable debug mode (`False` in production) |
| `ALLOWED_HOSTS` | Comma-separated allowed hostnames (required when `DEBUG=False`) |
| `POSTGRES_DB_NAME`, `POSTGRES_DB_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT` | PostgreSQL connection settings |
| `CML_EASY_POINTS`, `CML_MEDIUM_POINTS`, `CML_HARD_POINTS` | Point weights for cumulative solved score |
| `SCHEDULER_IS_ACTIVE`, `SCHEDULER_RUN_IMMEDIATE`, `SCHEDULER_IS_KONTESTS_ACTIVE` | Toggle background jobs and contest syncing |
| `ENABLE_BROWSABLE_API_LOGIN` | Enable DRF session login at `/api/auth/login/` for local browsing |
| `SENTRY_DSN` | Optional Sentry DSN (leave empty to disable) |
| `STATIC_URL` | Static files URL (default `/static/`) |

### 2. Run Locally (Pipenv)

```bash
pipenv install --dev
pipenv run python manage.py migrate
pipenv run csu
pipenv run python manage.py runserver
```

### 3. Run with Docker Compose

Create the external Docker networks configured in `.env` (if they don't already exist):

```bash
docker network create https_network
docker network create database_network
docker network create leetcode_bot_network
```

Build and start the service (migrations run automatically in `deployment/entrypoint.sh` before starting Gunicorn on port `8000`, mapped to `${PORT}`):

```bash
docker compose up --build -d
```

## API Overview

All `/api/v1/` endpoints require JWT authentication (`Authorization: Bearer <access_token>`) unless noted otherwise.

| Endpoint | Description |
| --- | --- |
| `GET /health/` / `GET /api/health/` | Unauthenticated liveness & DB health check |
| `POST /api/token/`, `/api/token/refresh/`, `/api/token/verify/` | Obtain, refresh, and verify JWT tokens |
| `POST /api/v1/auth/login/`, `POST /api/v1/auth/logout/` | Login with username/password and blacklist refresh tokens |
| `/api/v1/users/` | Manage LeetCode users, refresh profiles, avatar lookup, add/remove from channels |
| `/api/v1/channels/` | Manage channels (`chat_id`), `get-or-create`, refresh channel users, subscribe/unsubscribe |
| `/api/v1/channels/{chat_id}/users/` | Channel leaderboard, `simplified`, `track`, `rank`, and `statistics` |
| `/api/v1/tracks/` | Telegram-to-LeetCode user tracking records |
| `/api/v1/subscriptions/` | Channel contest notification subscriptions |
| `/api/v1/contests/` & `/api/v1/contest-notifications/` | Contest records and notification schedules |
| `GET /api/v1/admin/data/`, `POST /api/v1/admin/force-refresh/` | Staff-only system metrics, job statuses, and manual user refresh |

## Scheduled Jobs

Configured in [`scheduler/scheduler.py`](scheduler/scheduler.py) when `SCHEDULER_IS_ACTIVE=True`:

| Job ID | Schedule | Purpose |
| --- | --- | --- |
| `refresh_users_from_leetcode` | Every 30 minutes | Refresh stale LeetCode user stats |
| `update_users_cached_solved_stats` | Every 30 minutes | Recompute cached rolling-window solved counts (1d–365d) on users |
| `create_daily_statistics` | Daily at 09:00 | Snapshot daily solved counts for statistics charts |
| `refresh_kontests` | Hourly *(if `SCHEDULER_IS_KONTESTS_ACTIVE=True`)* | Sync upcoming programming contests |
| `notify_nearest_contests` | Daily at 08:00 *(if `SCHEDULER_IS_KONTESTS_ACTIVE=True`)* | Send upcoming contest notifications |

## Development

Run linters and type checks (`isort`, `black`, `mypy`):

```bash
pipenv run lint
```

Run tests:

```bash
pipenv run python manage.py test
```

## Related Projects

- [leetcode_bot_deluxe](https://github.com/madrigals1/leetcode_bot_deluxe) — Telegram bot frontend powered by this backend.

## License

This project is licensed under the [MIT License](LICENSE).
