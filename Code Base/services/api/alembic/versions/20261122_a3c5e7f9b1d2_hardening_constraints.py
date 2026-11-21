"""hardening: per-user check-in idempotency, review pagination index, SET NULL on submissions

- checkins: the idempotency key is unique per user, not globally, so one user's key can never
  collide with (or reveal) another user's check-in.
- reviews: composite (place_id, id) index for GET /places/{id}/reviews keyset pagination.
- spot_candidates.submitted_by: ON DELETE SET NULL so DELETE /users/me (FR-AUTH-05) no longer
  fails for users who submitted spots; the anonymous candidate stays in the moderation queue.

Revision ID: a3c5e7f9b1d2
Revises: 7f9a2c4d8e10
Create Date: 2026-11-22 10:00:00.000000
"""

from collections.abc import Sequence

from alembic import op

revision: str = "a3c5e7f9b1d2"
down_revision: str | None = "7f9a2c4d8e10"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    # --- checkins: unique(idempotency_key) -> unique(user_id, idempotency_key)
    op.drop_constraint("uq_checkins_idempotency_key", "checkins", type_="unique")
    op.create_unique_constraint("uq_checkins_user_id", "checkins", ["user_id", "idempotency_key"])

    # --- reviews: keyset pagination index
    op.create_index("ix_reviews_place_id_id", "reviews", ["place_id", "id"])

    # --- spot_candidates.submitted_by: ON DELETE SET NULL
    op.drop_constraint("fk_spot_candidates_submitted_by_users", "spot_candidates", type_="foreignkey")
    op.create_foreign_key(
        "fk_spot_candidates_submitted_by_users",
        "spot_candidates",
        "users",
        ["submitted_by"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    op.drop_constraint("fk_spot_candidates_submitted_by_users", "spot_candidates", type_="foreignkey")
    op.create_foreign_key(
        "fk_spot_candidates_submitted_by_users", "spot_candidates", "users", ["submitted_by"], ["id"]
    )

    op.drop_index("ix_reviews_place_id_id", table_name="reviews")

    # Fails if two users reused the same key after upgrade; clear such keys first if needed:
    #   UPDATE checkins SET idempotency_key = NULL WHERE idempotency_key IN (
    #     SELECT idempotency_key FROM checkins GROUP BY 1 HAVING count(*) > 1);
    op.drop_constraint("uq_checkins_user_id", "checkins", type_="unique")
    op.create_unique_constraint("uq_checkins_idempotency_key", "checkins", ["idempotency_key"])
