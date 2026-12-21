"""Release Probe composition root — wire the platform once.

``create_app`` mounts the app's modules behind the deny-by-default guard;
installed capabilities are discovered by entry point. App modules are mounted
**explicitly**: after ``uv run terp new module <name>``, import its
``module`` here and add it to the ``modules`` list below — a module that is
not listed serves no routes (the gate's mounted-modules test fails until it
is listed).
"""

from __future__ import annotations

import functools
import pathlib

from terp.capabilities.audit import persist_audit
from terp.core import create_app, get_settings
from terp.migrations import assert_migrations_current

from app.auth import login_module, me_module, principal_provider
from app.modules.proofs.module import module as proofs_module
from control_plane import control_plane


def build():
    # The same modules in every environment: a module is listed here always, never added
    # under a setting (terp guide capability).
    modules = [login_module, me_module, proofs_module]
    migrations_current = functools.partial(
        assert_migrations_current,
        app_root=pathlib.Path(__file__).resolve().parent,
        package="app",
    )
    return create_app(
        modules,
        title="Release Probe",
        principal_provider=principal_provider,
        discover_capabilities=True,
        control_plane=control_plane,
        audit_sink=persist_audit,
        require_token_revocation=True,
        # In production the app refuses to serve against a database that is behind
        # the code, missing a module's history, or holding a revision this code does
        # not define outside its schema window - a wrong schema fails loudly at boot
        # instead of at the first request. A database one expand-only migration run
        # ahead is the window: the previous release starts again on it (ADR 0185).
        migration_check=migrations_current if get_settings().is_production else None,
        # Everywhere else the app starts, and readiness answers 503 (`migrations`)
        # until the schema has caught up: the dev stack applies migrations when it
        # comes up, not when a running stack's code gains one (ADR 0221).
        migration_readiness=migrations_current,
    )


app = build()
