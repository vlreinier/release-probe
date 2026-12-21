"""``proofs`` table model — composes the kernel ``BaseTable`` (UUID + timestamps + OCC)."""

from __future__ import annotations

from typing import ClassVar

from sqlalchemy import Index
from sqlmodel import Field

from terp.core import BaseTable, RowAccess


class Proof(BaseTable, table=True):
    """``id`` / ``created_at`` / ``updated_at`` / ``version`` are inherited — never redeclared."""

    __tablename__ = "proof"
    __table_args__ = (Index("ix_proof_created_at", "created_at"),)
    row_access: ClassVar[RowAccess] = RowAccess.shared(
        reason="A replacement administrator must be able to check the original recovery marker."
    )

    sealed: str = Field(max_length=512)
