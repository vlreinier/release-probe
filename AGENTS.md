# AGENTS.md

This app is built on **Terp** — a secure-by-default platform. The architecture gate
enforces auth, authorization, audit, optimistic concurrency, pagination, input caps and
row scoping for you, with precise, fixable messages.

## This project's selections

- **API only** (ADR 0202) — this app has no frontend of its own: its clients are a native
  app, a site built elsewhere or other services, and the API is the one surface they share
  (`uv run terp openapi` writes the contract they type themselves from). There is no
  `frontend/`, no `web` service and no `conformance/` suite; `uv run terp new module <name>`
  scaffolds the backend slots only. In production the `api` unit is the deployment's only
  way in and publishes `API_PORT`; a browser client on another origin needs its origin in
  the environment's `BACKEND_CORS_ORIGINS`, which `CorsPolicy.from_environment()` in
  `control_plane/__init__.py` reads when the app is composed (never `*`).
- No optional capabilities selected — the base profile (auth, identity, users, groups,
  access, audit) only. Add capabilities later by adding the dependency + its
  composition-root wiring (`uv run terp guide capability`).

## Start here

Run every backend command through **uv** (`uv run …`): the `terp` CLI and the
project's Python live in the local `.venv`, not on the global PATH — a bare `terp`
or `python` will not resolve.

- **`uv run terp guide`** / **`uv run terp guide <topic>`** — the authoring guide.
  Run `uv run terp guide --list --format json` for the installed topic index.
  Topics: access, aggregates, append-only, business-rules, capability, changelog, dataview, dependencies,
    dependency-hygiene, deployment, design, environment, events, files, forms, frontend, idempotency,
    jobs, layouts, leases, logging, mail, maintenance, migrations, module, operations, outbox,
    ownership, package-boundaries, passwords, permissions, personal-data, policy, realtime,
    references, rules, secrets, security, service, soft-delete, tenancy, testing, theming.
- **`uv run terp --version`** — which platform this app is on, and a named warning
  when the lockstep pins disagree.
- **`uv run terp upgrade --check`** — whether a newer release covers the *whole*
  lockstep set, and the bump recipe (`--format json` for the same facts as data:
  `installed`, `current`, `target`, `covers_whole_set`, `stragglers`). Read
  `uv run terp guide changelog --since <the version you are on>` first — it renders only
  what you have not seen, leading with `### Security` and `### Upgrade notes`: a
  green gate proves the upgrade did not break the app, not that the release
  changed nothing the app should adopt. Where `deployment.json` says
  `"build": "generated"`, the upgrade is `copier update`, then the install
  (`uv sync`), then **`uv run terp deployment render`**, committed together: the
  template no longer writes the three production build files, the new release's
  generator does, and a missed render is red under `uv run terp verify --only generated`.
- **`uv run terp maintenance`** — what this app should maintain, as a report that
  changes nothing: a newer platform, a scaffolding behind it, a locked package with a
  published advisory (and the version that fixes it), a moved base image under
  `"build": "own"`. It is not a gate: it exits 0 whatever it finds, and a source it could
  not ask is a finding of its own. Run it on a schedule as `uv run --frozen terp
  maintenance --format json`, so uv never re-locks the app unattended;
  `uv run terp guide maintenance` says what each finding asks of you.
- **`uv run terp inspect capabilities`** — every maintained `terp-cap-*` package:
  what this app already has, what it can adopt, the exact `uv add` line and the
  composition-root wiring. **Read this before building infrastructure by hand** —
  durable delivery, realtime push, background jobs, scheduling, file storage,
  multi-tenancy, signed webhooks, outbound HTTP (`terp-cap-egress` — the rule over
  outbound calls names it, and hand-rolling one gets refused), sending e-mail
  (`terp-cap-mail` — `smtplib` is refused by the same rule) and shared
  multi-replica state are already solved.
- **`uv run terp verify`** — the one-command gate: runs the declared verification
  profile (`--profile quick` for per-edit static checks, `--profile full` for the
  merge bar CI enforces, `--profile release` before shipping). `--list` shows what a
  profile runs; `--format json` emits the machine envelope with every check's
  Terp Standard check report embedded.
- **`uv run terp check --budget escape-hatch-budget.json`** / **`uv run pytest`** — the gate is the source of truth.
  Green means compliant; red names the fix. `uv run terp check --format json` emits
  structured violations (rule, file, line, message, and the `uv run terp guide` fix
  recipe) for tools and agents; `--format check-report` emits the Terp Standard
  check-report document (catalog-attributed findings + the evaluated-rule inventory).
- **`uv run terp dev`** — run the API (:22100), with an OpenAPI preflight
  so `openapi.json` stays current for the clients that type themselves from it. Not 8000 and 5173: every host
  port Terp binds by default sits in a range Terp owns (web 21100+, api 22100+, deploy
  23100+), because 8000 and 5173 are where a developer's *other* applications live.
- **`uv run terp new module <name>`** — scaffold the five slots.
  **`uv run terp inspect control-plane`** — your roles, permissions, and per-module
  authority map.
- **`authz-surface.json`** — which role reaches which route (ADR 0209), who sees and
  changes each table's rows, and which routes return personal data (ADR 0238), pinned. Never write
  it again to turn `uv run terp verify` green: a change to who can reach what is a
  person's decision (in Terp Studio, the app's owner approves it), and the file records
  what they approved. A route the check cannot place is code to fix: declare it on the
  module's own router. The deployed app compares the routes it serves with this file when
  it starts, and does not start on a difference (ADR 0212), so the file moves in the same
  change as the code it describes.
- Before adding a service branch for a row invariant, calculated column or status move,
  run `uv run terp guide business-rules`. Bind supported decisions on the table and use a
  custom service for other logic. Inspect the live rules with `uv run terp inspect schema --format surface`.
  Run `uv run terp verify --only rule-bounds` after changing decimal limits. Review the
  named rules with their owner if the highest floor exceeds the lowest ceiling.
- Compare changes with the business owner before updating `rules-surface.json`. Never
  regenerate the pin or write an approval to clear a check. Only the business owner
  records acceptance or retirement of the exact revision in `rules-approvals.json`.
  Require owner review of that file in repository settings. The deployed app compares the
  rules it declares with `rules-surface.json` when it starts, and does not start on a
  difference (ADR 0231).
- A module's manifest says which business decisions its owner reviews (`decisions=` on its
  `ModuleSpec`, ADR 0233): `Decisions(...)` names each rule its tables declare and each
  decision made in code as `Custom(...)`, while `Decisions.selective()` and
  `Decisions.code_only()` claim less. `uv run terp new module` writes `Decisions()`, unless
  `[tool.terp] decisions` in `pyproject.toml` records another level: when you declare a rule
  or make a business decision in Python, name it there in the same change. `uv run terp inspect decisions` shows them. Taking a decision out of a
  set, or lowering a module's level, takes it out of the owner's review: that is the owner's
  call, never a way to clear a refusal.

## Runtime environment variables

The app declares its own run-time variables in the checked-in
`environment.schema.json`; Studio renders exactly those declarations into the
per-environment `.app.env`. When a feature adds or removes a backend run-time
variable, update the manifest in the same change:

- Preserve existing declarations and declare only variables the app actually reads.
- Names are UPPER_SNAKE (`^[A-Z][A-Z0-9_]{0,63}$`). Never shadow platform-owned
  `SECRET_KEY`, `POSTGRES_PASSWORD`, `DATABASE_URL`, `ENVIRONMENT`, `WEB_PORT`,
  `BACKEND_CORS_ORIGINS` or `TERP_RELEASE_TAG`; never put frontend build-time `VITE_*`
  values here.
- Mark tokens, passwords, API keys and client secrets with `"format": "secret"`.
  Never write secret values into the manifest, `.env`, source, tests, prompts or logs.
- **Never also list a declared variable in a compose `environment:` block.** Compose
  resolves `environment:` over `env_file:`, so the `.app.env` value would never reach
  the container — in every environment, including one with no `.env` at all, where
  `${VAR:-}` still wins with an empty string. One owner per variable: either the app
  declares it (`.app.env` is its seam) or compose owns it, never both.
  `uv run terp verify --only env-seams` fails on that overlap.
- Set `"resolvedBy"` on any variable holding an address — it cannot be inferred from
  the name or type, and getting it wrong fails at run time far from the cause:
  - `container` — a service on the compose network dials it. Use the **service name**
    (`http://api:8000`). A loopback address here is the container itself.
  - `host` — your shell dials it, outside the network (`http://127.0.0.1:8000`).
  - `browser` — the user's browser is sent there; a host address is correct
    (this is why `OIDC_REDIRECT_URI` is a `.env` forward and not a declaration).
- Do not create/edit `.app.env` in a Studio-managed environment; Studio owns
  environment-specific values and renders it there. Locally, `cp .app.env.example
  .app.env` — running the inner loop on the deployed seam is how divergence surfaces
  here rather than in production.
- **Declaring a job or a schedule? Declare `JOB_SYSTEM_ACTOR_ID` here too**, with
  `"requiredIn": ["production"]` and NOT in `required`. It is the principal a background
  write is stamped with when no user originated the work, and production refuses to boot
  without one, while the development loop only warns. It belongs in the manifest rather
  than in code because the id is a service principal in a particular database, and one
  image runs against several — `create_app` resolves it, so there is no env read to
  write. Golden rule 10.
- Add concise titles/descriptions; use `required` only when the app cannot operate
  without the variable **anywhere**. A value only some environments need gets
  `"requiredIn"` instead: a list of `ENVIRONMENT` values (`local`, `staging`,
  `production`) where it must be set. Studio then asks for it only there — never in the
  development loop for a value only a deployment can supply. Validate the JSON and run
  the relevant gate after editing.
- **Keep every text field to 500 characters** (`type`, `title`, `description`,
  `format`, `group`, `resolvedBy`), and the manifest to 50 variables. Studio's reader
  fails closed on the **whole file**: one over-long `description` and every declaration
  — the app's secrets included — stops being rendered into `.app.env`. A description
  that fully explains a variable is easily past the cap; write the long version here or
  in the code and keep the manifest's to a sentence or two.
  `uv run terp verify --only env-seams` refuses the manifest before Studio has to.

Full explanation of the two seams and their precedence: `uv run terp guide environment`.

## Definition of done

A change is done only when the whole gate is green — never claim success before
it is. One command runs everything:

```bash
uv run terp verify --profile full   # the merge bar: exactly what CI enforces
```

Or run the halves individually (useful for narrower reruns while iterating):

```bash
uv run pytest                         # backend gate (architecture, migrations, mounted modules)
```

Seven of the profile's checks ask questions the test suite cannot, and each of them
reddens for a reason no test failure will explain:

- `production-readiness` — would this app boot in production? Three refusals are
  decided by what the control plane declares (an unsafe security config, a password
  policy with no strength floor, background work naming no actor), and outside
  production they only log. A green gate over one of them agrees with a deployment
  that will not start. It also asks whether `docker-compose.prod.yml` runs a `worker`
  for declared jobs and a `scheduler` for declared schedules: nothing refuses that at
  boot, so the API comes up healthy and the work never runs.
- `deploy-safety` — would this deployment ship something that cannot be taken back?
  Properties of `docker-compose.prod.yml`, never its shape.
- `workbench` — can a tool still navigate this app? `workbench.json` declares which
  parts of the development topology are load-bearing; this audits the declaration
  against the compose file it describes.
- `deployment` — does `deployment.json` tell the truth about the deployment? It
  declares the units a deploy tool drives; this checks every claim against the
  production profile and the app, never whether the topology is approved. Deploy policy
  (who may publish, approvals, gate policy) never belongs in it: `uv run terp guide deployment`.
- `locks` — can the production images be built from what is committed? They install
  exactly `uv.lock`, so a dependency added to a manifest
  without re-locking is an image that cannot be built. After changing a dependency, run
  `uv lock` and commit the lock with the manifest. Red for
  an app whose `deployment.json` declares units; a note for any other.
- `generated` — are the production build files the framework's render? Where
  `deployment.json` says `"build": "generated"`, `Dockerfile.prod`
  and `docker-compose.prod.yml` are rendered from it: change `deployment.json`, run
  `uv run terp deployment render`, and commit both. Never edit the two files by hand; a
  copy that is not the render is red, and so is a `deploy_build` in `.copier-answers.yml`
  that disagrees. `uv run terp deployment adopt --build generated` (or `--build own`, back)
  moves the app between the two states and writes both files. Silent for any other state.
- `diff-mutation` — would a test notice each line this change writes going wrong? It
  runs mutmut on the functions the change writes and is red for every mutant on a
  changed line that no test fails on, naming the line and showing the mutant. Write the
  test that tells the two apart. `# pragma: no mutate` is a person's decision, never
  yours: it stands only beside a counted `# arch-allow-no-mutation-pragmas` marker, and
  its `block`, `start` and `end` forms not at all (`uv run terp guide testing`).


Two boundaries are never autonomous agent decisions:

- Never add an opt-out marker or raise an escape-hatch budget. Fix the underlying
  violation; if that is impossible, leave the check red and report the exact human
  approval or platform capability required.
- When `uv run terp guide <rule>` says no sanctioned construct exists, stop before
  implementing a forbidden substitute. Do not hide it behind a helper, marker, budget
  change, or static/local replacement that changes the requested behavior.

## Golden rules

1. Table models inherit `BaseTable`; never redeclare id/created_at/updated_at/version.
2. Services subclass `BaseService`; add *always-on* read filters via
   `business_filters()` — it returns a *sequence of SQLAlchemy conditions* that are
   ANDed into every read (e.g. `return (Model.archived == False,)`), never a dict or
   keyword map; never override `base_query`. A *per-request* filter or sort (a query
   parameter) is declared on the service with `filterable` / `sortable` and passed to
   `list(..., filters=..., sort=...)` — an undeclared field is refused, and both
   compose on top of `base_query()`. Never hand-write a `list()` override to do it
   (`uv run terp guide service`).
3. Every write goes through the service; never call `session.add`/`commit` yourself.
4. Each module declares a `ModuleSpec` with a `Policy` (deny-by-default).
5. Routes set `response_model` to a Read DTO (never the table model); paginate with `Page[T]`.
6. Cap every input string with `Field(max_length=...)`.
7. Import only the `terp.core` public surface + declared capabilities.
8. Added or changed a database model? Generate its migration in the same change:
   `uv run terp migrate make <module_name>` (the app refuses to boot behind on
   migrations, and the test gate fails when migrations drift from the models).
9. Every route declares the **operation** it performs, and the one catalog those
   declarations are checked against lives in `control_plane/`. Two halves, two files:
   your own operations go in `control_plane/app_operations.py` (yours, never rewritten
   by an upgrade), and a capability is folded into `control_plane/operations.py` by
   **splatting its published set** — `*AUTH_OPERATIONS`, never the constants behind it.
   Naming them one by one makes that file an inventory of somebody else's router: the
   day a release adds a route, the boot is refused and the only repair is to read the
   capability's source. `uv run terp guide operations`.
10. A declared **job or schedule names the actor its writes are stamped with**.
   Production refuses to boot without one, because a background write whose
   `created_by_id` answers nobody is the one answer a provenance column must not give.
   Supply it by declaring `JOB_SYSTEM_ACTOR_ID` (above) — or set
   `ControlPlane(job_system_actor_id=...)` if the app resolves its principal another
   way. `uv run terp jobs list` shows the actor, or says plainly that there is none.
11. **A module ships tests.** Every wired `modules/<name>` needs at least one, in
   `tests/<name>/test_*.py` (what `terp scaffold` emits) or a flat
   `tests/test_<name>_*.py`. The gate refuses a module with neither.
   The modules `app/main.py` hands to `create_app` are the same in every environment:
   never add one under a condition (`module_list_is_unconditional`). A module whose
   configuration is per environment is mounted always and refuses while it has none.
   App code calls the framework and never replaces its functions: no assignment to, or
   `setattr` on, something imported from `terp`, `fastapi` or `starlette`, and no
   `mock.patch` of it outside a test (`no_framework_patching`).
12. **Production refuses several boots the inner loop only warns about.** Each is
   decided by what the control plane declares, so each is fixable here and now:
   - CORS is declared — `CorsPolicy.from_environment()`, which takes the browser origins
     from each environment's `BACKEND_CORS_ORIGINS` and serves none where it names none,
     `CorsPolicy.allow([...])` for origins fixed in source, or
     `CorsPolicy.disabled(reason=...)` for a server-to-server API. Unset is refused,
     and so is `'*'`.
   - The password strength floor stays: `PasswordPolicy.default()`, and never a
     `min_length` under the safe floor the refusal names.
   - Rate limiting stays enabled. A `rate_limit_overrides` entry may lower or raise a
     limit for one path prefix; it may not remove it.
   - A declared job or schedule names its actor (rule 10).

   `uv run terp verify --only production-readiness` asks all of these, so the answer
   arrives on the gate rather than on deployment day.
13. **A stamp is written by the platform, never by hand**, and a read that hands
   guarded data to someone is recorded with `emit_disclosure(...)` — the read
   counterpart of `emit_audit`, for the case where nothing was written but something
   was seen.
14. **A release is cut by `.github/workflows/release.yml`, on a `v*` tag, and nowhere
   else.** It builds, gates and signs on separate runners, and the key stays in a key
   service; the README's "Releases" section says how to set it up. Never give its jobs a credential they
   do not hold today, never put a private key in a secret, and never add a step that runs
   the app's code to `sign`, the one job that reaches the key.
15. **Every table says who sees and changes its rows.** Declare
   `row_access: ClassVar[RowAccess]` on the table class itself: `RowAccess.owner()` when
   each row is one person's (compose `OwnedMixin`; `seen_by=Roles.ADMIN` lets a role read
   every row), `RowAccess.owner_writes(reason="...")` when everyone reads and only the
   owner changes, `RowAccess.shared(reason="...")` when no row has an owner. A wider form's
   reason is a sentence in a string literal. The gate refuses a table that declares none
   (`tables_declare_row_access`, no opt-out marker), and `create_app` will not start while
   a table a module's declared service binds declares none.
   `terp scaffold` writes the form its profile means. `uv run terp guide ownership`.

Add a module: `uv run terp new module <name>` → fill the slots → **mount it in
`app/main.py`** (import its `module`, add it to the `modules` list — unmounted
modules serve no routes) → `uv run terp migrate make <name>` →
`uv run terp openapi` (the committed API contract `openapi.json`, which every client types itself from) → `uv run terp check --budget escape-hatch-budget.json`.

