"""``proofs`` table model — composes the kernel ``BaseTable`` (UUID + timestamps + OCC)."""

from __future__ import annotations

from sqlmodel import Field

from terp.core import BaseTable


class Proof(BaseTable, table=True):
    """``id`` / ``created_at`` / ``updated_at`` / ``version`` are inherited — never redeclared."""

    __tablename__ = "proof"

    sealed: str = Field(max_length=512)
