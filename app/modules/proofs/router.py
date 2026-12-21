"""Exercise the administrator's real HTTP route on either side of host loss."""

from fastapi import APIRouter

from terp.core import SessionDep, operation

from app.modules.proofs.schemas import ProofRead
from app.modules.proofs.service import ProofService
from control_plane.app_operations import PROOF_CHECK, PROOF_CREATE

router = APIRouter(tags=["proofs"])
_service = ProofService()


@router.post("/", response_model=ProofRead, status_code=201)
@operation(PROOF_CREATE)
def create_proof(session: SessionDep) -> ProofRead:
    return _service.plant(session)


@router.get("/", response_model=ProofRead)
@operation(PROOF_CHECK)
def check_proof(session: SessionDep) -> ProofRead:
    return _service.check(session)
