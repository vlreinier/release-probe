"""Only the count and digest leave the service."""

from sqlmodel import Field

from terp.core import BaseSchema


class ProofCreate(BaseSchema):
    sealed: str = Field(max_length=512)


class ProofRead(BaseSchema):
    count: int
    digest: str = Field(max_length=64)
