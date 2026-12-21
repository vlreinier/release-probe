# Release Probe

Built on **Terp** — secure-by-default by construction. The composition root is
`app/main.py`; the only editable surface is `app/modules/`.

## Setup

```bash
uv sync                               # backend deps (creates ./.venv and uv.lock)
uv run terp deployment render         # the production build files, from deployment.json
# who can reach which route, pinned: write it once and commit it
uv run terp inspect access --app app.main:build --format surface > authz-surface.json
uv run terp check --budget escape-hatch-budget.json   # the architecture gate; CI runs it inside terp verify --profile full
uv run terp dev                       # runs the API (:22100); this app has no frontend of its own
```

Backend commands run through `uv run …` — the `terp` CLI and the project's Python
live in the local `.venv`, not on the global PATH.

**Commit `authz-surface.json`.** It records which role reaches which route (ADR 0209), who
sees and changes each table's rows, and which routes return personal data (ADR 0238), and
`uv run terp verify` refuses a change to that the file does not record, naming each one as a
widening or a narrowing. Write the file again, with the command above, only once a person
has approved what changed, and in the same change, so the diff shows what they approved.
The production image carries the file, and the app compares the routes it serves with it
before it serves: on a difference it does not start (ADR 0212). In development the same
difference is a warning.

**Commit `uv.lock`.** CI installs exactly it (`uv sync --locked`) and so does the production
image, so what ships is what the gate ran. After changing a dependency, `uv lock` (or `uv
add`) brings the lock along; a lock left behind fails the build, and `uv run terp verify
--only locks` names the file and the command before it gets that far.

**This app has no frontend of its own** (an API-only app): its clients are a native app, a
site built elsewhere or other services, and they reach it through the API. No starter module
ships — sign-in, admin and audit are wired, and a fresh checkout is gate-green as-is.
`uv run terp new module <name>` (named after your actual domain) adds the first module:
model, migration, service, policy and router.

`uv run terp dev` refreshes the OpenAPI contract, then runs uvicorn, restarting it when a
Python source of the app changes; Ctrl+C stops it. It answers on the host port claimed for
this checkout (`uv run terp ports show` prints it): the same one a workbench and `docker
compose` use, claimed on first run past any port another application on this machine already
holds. Without Docker the settings default to an in-memory SQLite database, which the app can
boot on but no migration can act on — `uv run terp migrate upgrade` refuses it rather than
report success against a database that disappears with the process. So set
`DATABASE_URL=sqlite:///./dev.db` in `.env` and run `uv run terp migrate upgrade` once (the
Compose workbench below does all of this with Postgres instead).

## First production deployment

With the bundled PostgreSQL service, select both `docker-compose.prod.yml` and
`compose.runtime-role.yml`. Provision a separate runtime login, run migrations and
grant it the application's data privileges before starting the API. The single-host
quickstart includes the exact commands. [Deployment guide](https://github.com/AITT-NL/terp-framework/blob/main/docs/DEPLOYMENT.md#quickstart-single-host)

If you add a worker that calls this API over the network, give it a scoped
service account and an HTTPS URL with a certificate it can verify. Keep the
database credentials and API signing key with the services that use them.
After deployment, confirm a permitted API call succeeds from the worker's own
network using its normal identity. A healthy web page exercises a different path.

## Releases

`.github/workflows/release.yml` cuts a signed release on a `v*` tag: it builds, gates and
signs the images on separate runners, with the signing key kept in a key service, and attaches
`release.dsse.json` to a GitHub release for the tag. It needs a key, a few repository variables
and the repository's tag and review rules first, and until then it refuses at its first step
and names what is missing. [Setting it up](https://github.com/AITT-NL/terp-framework/blob/main/docs/DEPLOYMENT.md#releasing-from-the-apps-own-ci)

## Upgrading Terp

Terp releases in lockstep: every `terp-*` pin and every `@terpjs/*` dependency moves to the
same version together. Bump them all, then re-lock **with a fresh index read**:

```bash
uv sync --refresh                     # --refresh: see below
uv run terp verify --profile full
```

The install rewrites
`uv.lock`; commit it with the bumped pins.

Where `deployment.json` says `"build": "generated"`, the production build files
(`Dockerfile.prod`, `docker-compose.prod.yml`) are the
framework's: after the install, run `uv run terp deployment render` and commit what it
writes with the locks. A missed render turns `uv run terp verify --only generated` red.

A release publishes its distributions one at a time, so a cached index can hold a version
gap for minutes after the tag. uv reports that gap as `no version of terp-cap-<x>==<v>` —
indistinguishable from "this package was never released", and `uv run <anything>` re-resolves
first, so every command you reach for to diagnose it fails the same way with no output.
`--refresh` is the fix; suspect the cache before you suspect the release.

## Run with Docker

For a prod-parity stack (Postgres, not SQLite) that seeds itself and live-reloads on edits:

```bash
cp .env.example .env      # optional: set a strong SECRET_KEY
uv run terp docker dev    # (or: docker compose watch)
```

This builds the images, brings up Postgres, runs the migrations, seeds a usable admin
(`admin@example.test`, password `correct horse battery staple`), then serves
the API (`:22100`) — editing `app/` live-syncs into the running container. A dependency
change (`uv add`) rebuilds the image and brings every service on it back up, and a saved `.app.env` or
`.env` is applied to the running stack by `uv run terp docker dev` itself
(`uv run terp guide environment`). The one-off `app/seed.py` is where you put demo data worth
working against; production bootstraps its first admin with
`uv run terp user create <email> --role admin` instead (never `terp seed`).

## Add a module

```bash
uv run terp new module billing        # scaffolds the five slots
# mount it in app/main.py: import its `module`, add it to the modules list
uv run terp migrate make billing      # autogenerated migration
uv run terp check --budget escape-hatch-budget.json
```

See `AGENTS.md` and `uv run terp guide` for the authoring rules.

## Clients

This app has no frontend of its own: a native app, a site built elsewhere or another service
is its client, and the API is the one surface they share. `uv run terp openapi` writes the
contract (`openapi.json`) every client types itself from, and `uv run terp verify` holds the
committed copy to the live app. A browser client on another origin needs its origin in the
environment's `BACKEND_CORS_ORIGINS`, as a JSON list (`["https://app.your-domain.example"]`,
never `*`, which is refused): `control_plane/__init__.py` declares
`CorsPolicy.from_environment()`, which reads it when the app is composed. A native app or a
server needs nothing. In production the `api` unit is the deployment's only way in and publishes
`API_PORT` (23200 unless the deployment says otherwise). That port is uvicorn itself, which
neither terminates TLS nor times out a client that sends its request slowly, so production puts
a reverse proxy, a load balancer or an ingress in front of it (ADR 0202), counted in
`trusted_proxy_hops` (`control_plane/__init__.py`). A deploy tool's own edge is not counted
there: the Terp runner sets `TERP_EDGE_HOPS` on the units it serves through its edge, and the
framework adds that hop to the count (ADR 0220).

## Prove recovery after a key change

On an empty, disposable database, an administrator calls `POST /api/v1/proofs/`
once with no body. The service seals a fresh random marker and returns a count
of one and its SHA-256 digest. Check `GET /api/v1/proofs/` before backup and
again on the replacement host after the framework has re-sealed the rows.
Both reads must match the original nonempty digest and count. The check fails
closed on missing, duplicate, damaged or fallback-only data. Neither route
returns the marker or its stored ciphertext. The fixture accepts no user data.
