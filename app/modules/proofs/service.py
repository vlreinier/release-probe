"""A single-use restore fixture. Its own domain participates in the standard re-seal."""

import hashlib
import secrets

from sqlmodel import Session

from terp.core import BaseService, BaseUpdateSchema, SealingDomain

from app.modules.proofs.models import Proof
from app.modules.proofs.schemas import ProofCreate, ProofRead

_MARKER = SealingDomain("proofs.marker", b"proofs.restore-marker.v1")


def _digest(marker: str) -> str:
    return hashlib.sha256(marker.encode("ascii")).hexdigest()


class ProofService(BaseService[Proof, ProofCreate, BaseUpdateSchema]):
    model = Proof

    def plant(self, session: Session) -> ProofRead:
        marker = secrets.token_hex(32)
        self.create(session, ProofCreate(sealed=_MARKER.seal(marker)))
        return ProofRead(count=1, digest=_digest(marker))

    def check(self, session: Session) -> ProofRead:
        rows, total = self.list(session, skip=0, limit=1)
        if total == 1 and len(rows) == 1:
            opened = _MARKER.open(rows[0].sealed)
            if opened is not None:
                marker, fallback = opened
                if marker and not fallback:
                    return ProofRead(count=1, digest=_digest(marker))
        return ProofRead(count=0, digest="")
