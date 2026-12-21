"""``proofs`` manifest — the entire public surface; profile ``role-gated``."""

from __future__ import annotations

from terp.core import ADMIN, Decisions, ModuleSpec, Policy

from app.modules.proofs.router import router
from app.modules.proofs.service import ProofService

module = ModuleSpec(
    name="proofs",
    router=router,
    policy=Policy(read=ADMIN, write=ADMIN),
    services=(ProofService,),
    decisions=Decisions(),
)
