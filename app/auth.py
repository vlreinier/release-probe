"""Login wiring — the auth capability backed by the identity user store.

``principal_provider`` is the revocable seam (re-checks ``is_active`` + the token epoch
every request), so ``create_app(require_token_revocation=True)`` accepts it and the
secure path is the default. ``terp guide capability`` covers tenancy / events wiring.
"""

from __future__ import annotations

from terp.capabilities.auth import build_login_module, build_me_module
from terp.capabilities.identity import IdentityService, RefreshTokenService
from terp.capabilities.users import UsersService

from control_plane import control_plane

_identity = IdentityService(control_plane.permissions)
_refresh = RefreshTokenService()
_users = UsersService(refresh_revoker=_refresh.revoke_all_for_user)

principal_provider = _identity.principal_provider()
login_module = build_login_module(
    _identity.authenticate,
    token_version_resolver=_identity.token_version_for,
    revoke_sessions=_users.revoke_sessions,
    refresh_issuer=_refresh.issue,
    refresh_rotator=_refresh.rotate,
    refresh_revoker=_refresh.revoke_presented,
    principal_resolver=_identity.principal_for_id,
    require_refresh=True,
)
# GET /api/v1/me — the authenticated caller's own identity (ADR 0044).
me_module = build_me_module(_identity.current_user)
