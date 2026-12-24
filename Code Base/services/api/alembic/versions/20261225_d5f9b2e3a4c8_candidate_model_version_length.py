"""spot_candidates.model_version: 40 -> 200 characters

The discovery batch stores the versions of M1, M2 and M3 together, which is longer than
40 characters once trained models are used, so importing candidates failed.

Revision ID: d5f9b2e3a4c8
Revises: c4e8a1d2f3b7
Create Date: 2026-12-25 03:00:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "d5f9b2e3a4c8"
down_revision: str | None = "c4e8a1d2f3b7"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.alter_column(
        "spot_candidates",
        "model_version",
        existing_type=sa.String(40),
        type_=sa.String(200),
        existing_nullable=True,
    )


def downgrade() -> None:
    op.alter_column(
        "spot_candidates",
        "model_version",
        existing_type=sa.String(200),
        type_=sa.String(40),
        existing_nullable=True,
        postgresql_using="left(model_version, 40)",
    )
