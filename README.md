# PyMercury v2

Web framework skeleton in Python with FastAPI, SQLAlchemy, Jinja, Tailwind, and hexagonal architecture.

## Getting Started

```bash
make install
make dev
```

The application will be available at `http://127.0.0.1:8000`.

## Access

- Public area: `/`
- Admin panel: `/admin/login`
- Default admin user: `admin`
- Default admin password: `admin`

You can change the credentials with environment variables:

```bash
ADMIN_USERNAME=myuser ADMIN_PASSWORD_HASH='generated_hash' make dev
```

## Configuration

The `.env_example` file contains all configurable project variables. You can use it as a template for your local `.env`:

```bash
cp .env_example .env
```

The app reads these variables from the environment:

- `APP_NAME`: visible application name.
- `DATABASE_URL`: SQLAlchemy connection URL; defaults to `sqlite:///data/app.db`.
- `SECRET_KEY`: key used to sign the admin session cookie.
- `ADMIN_USERNAME`: admin panel username.
- `ADMIN_PASSWORD_HASH`: admin panel password hash.
- `UPLOAD_DIR`: directory for images uploaded from the admin panel.
- `FOOTER_TEXT`: text shown in the footer on every page.

To generate a password hash:

```bash
make encode-password PASSWORD=mypassword
```

The command prints the value you should use in `ADMIN_PASSWORD_HASH`. If you omit `PASSWORD`, the script will ask for it interactively:

```bash
make encode-password
```

Hashes contain `$` characters; if you write them in `.env` or pass them through the shell, wrap the value in single quotes.

To load `.env` when running locally, export it in your shell before starting the app, for example:

```bash
set -a
. ./.env
set +a
make dev
```

## Structure

- `app/domain`: domain entities and contracts.
- `app/application`: use cases.
- `app/infrastructure`: database, ORM, and concrete repositories.
- `app/adapters/http`: HTTP routes for public and admin areas.
- `app/templates/user`: public layout and views.
- `app/templates/admin`: admin panel layout and views.
- `app/static/uploads`: images uploaded by administrators.

## Admin Content

The admin panel includes CRUD screens for:

- articles, including text, image, publication status, and assigned tags;
- tags, which can be assigned to one or more articles.

## Dependencies

Edit `requirements.in` and run:

```bash
make requirements
```

This compiles `requirements.txt` with `pip-compile`.

## Tests

The project includes an initial `pytest` suite in `tests/`.

```bash
make test
```

The tests cover:

- slug generation and article use cases;
- persistence with the SQLAlchemy repositories on SQLite;
- loading the base public and admin templates;
- basic admin panel security validation.
