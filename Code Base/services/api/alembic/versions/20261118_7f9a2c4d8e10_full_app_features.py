"""full app features: saved places, password reset, guides, experiences, bookings, social & notifications

Revision ID: 7f9a2c4d8e10
Revises: 313ab2bed6bd
Create Date: 2026-11-18 03:30:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "7f9a2c4d8e10"
down_revision: str | None = "313ab2bed6bd"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


booking_status_enum = postgresql.ENUM(
    "pending", "confirmed", "completed", "cancelled", name="booking_status", create_type=False
)
booking_type_enum = postgresql.ENUM("guide", "experience", name="booking_type", create_type=False)
notification_type_enum = postgresql.ENUM(
    "hazard", "booking", "verification", "trip", "system", name="notification_type", create_type=False
)
group_role_enum = postgresql.ENUM("owner", "member", name="group_role", create_type=False)
vehicle_type_enum = postgresql.ENUM(
    "car", "suv_4x4", "motorbike", "public", name="vehicle_type", create_type=False
)


def upgrade() -> None:
    bind = op.get_bind()
    for enum_type in (booking_status_enum, booking_type_enum, notification_type_enum, group_role_enum):
        enum_type.create(bind, checkfirst=True)

    # --- password_reset_tokens
    op.create_table(
        "password_reset_tokens",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("token_hash", sa.String(length=64), nullable=False, unique=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("used_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_password_reset_tokens_user_id", "password_reset_tokens", ["user_id"])

    # --- saved_places
    op.create_table(
        "saved_places",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "place_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("places.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("user_id", "place_id", name="uq_saved_places_user_id"),
    )
    op.create_index("ix_saved_places_user_id", "saved_places", ["user_id"])
    op.create_index("ix_saved_places_place_id", "saved_places", ["place_id"])

    # --- guides
    op.create_table(
        "guides",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("region_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("regions.id"), nullable=False),
        sa.Column("full_name", sa.String(length=120), nullable=False),
        sa.Column("phone", sa.String(length=32), nullable=True),
        sa.Column("bio", sa.Text(), nullable=True),
        sa.Column("languages", sa.ARRAY(sa.String(length=32)), nullable=False, server_default="{}"),
        sa.Column("specialties", sa.ARRAY(sa.String(length=48)), nullable=False, server_default="{}"),
        sa.Column("vehicle_type", vehicle_type_enum, nullable=False, server_default="suv_4x4"),
        sa.Column("daily_rate_pkr", sa.Integer(), nullable=False),
        sa.Column("rating", sa.Float(), nullable=False, server_default="4.8"),
        sa.Column("trips_completed", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("avatar_url", sa.Text(), nullable=True),
        sa.Column("is_verified", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_guides_region_id", "guides", ["region_id"])

    # --- experiences
    op.create_table(
        "experiences",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("region_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("regions.id"), nullable=False),
        sa.Column("slug", sa.String(length=120), nullable=False, unique=True),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("subtitle", sa.String(length=200), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("duration_days", sa.SmallInteger(), nullable=False, server_default="3"),
        sa.Column("price_pkr", sa.Integer(), nullable=False),
        sa.Column("rating", sa.Float(), nullable=False, server_default="4.8"),
        sa.Column("review_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("category", sa.String(length=48), nullable=False, server_default="Mountains"),
        sa.Column("image_url", sa.Text(), nullable=True),
        sa.Column("inclusions", postgresql.JSONB(), nullable=False, server_default="[]"),
        sa.Column("highlights", postgresql.JSONB(), nullable=False, server_default="[]"),
        sa.Column("is_featured", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_experiences_region_id", "experiences", ["region_id"])
    op.create_index("ix_experiences_slug", "experiences", ["slug"])

    # --- bookings
    op.create_table(
        "bookings",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("booking_code", sa.String(length=32), nullable=False, unique=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("region_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("regions.id"), nullable=False),
        sa.Column("booking_type", booking_type_enum, nullable=False),
        sa.Column(
            "guide_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("guides.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "experience_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("experiences.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("guests", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("days", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("total_pkr", sa.Integer(), nullable=False),
        sa.Column("commission_pkr", sa.Integer(), nullable=False),
        sa.Column("status", booking_status_enum, nullable=False, server_default="pending"),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_bookings_booking_code", "bookings", ["booking_code"])
    op.create_index("ix_bookings_user_id", "bookings", ["user_id"])
    op.create_index("ix_bookings_region_id", "bookings", ["region_id"])
    op.create_index("ix_bookings_status", "bookings", ["status"])

    # --- family_share_sessions
    op.create_table(
        "family_share_sessions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "trip_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("trips.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("share_code", sa.String(length=32), nullable=False, unique=True),
        sa.Column("recipient_label", sa.String(length=80), nullable=False, server_default="Family"),
        sa.Column("last_lat", sa.Float(), nullable=True),
        sa.Column("last_lng", sa.Float(), nullable=True),
        sa.Column("battery_pct", sa.SmallInteger(), nullable=True),
        sa.Column("last_ping_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_family_share_sessions_trip_id", "family_share_sessions", ["trip_id"])
    op.create_index("ix_family_share_sessions_user_id", "family_share_sessions", ["user_id"])
    op.create_index("ix_family_share_sessions_share_code", "family_share_sessions", ["share_code"])

    # --- trip_members
    op.create_table(
        "trip_members",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "trip_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("trips.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("role", group_role_enum, nullable=False, server_default="member"),
        sa.Column("invite_code", sa.String(length=24), nullable=True),
        sa.Column("joined_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("trip_id", "user_id", name="uq_trip_members_trip_id"),
    )
    op.create_index("ix_trip_members_trip_id", "trip_members", ["trip_id"])
    op.create_index("ix_trip_members_user_id", "trip_members", ["user_id"])
    op.create_index("ix_trip_members_invite_code", "trip_members", ["invite_code"])

    # --- trip_photos
    op.create_table(
        "trip_photos",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "trip_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("trips.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "place_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("places.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("image_url", sa.Text(), nullable=False),
        sa.Column("caption", sa.String(length=300), nullable=True),
        sa.Column("taken_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_trip_photos_trip_id", "trip_photos", ["trip_id"])
    op.create_index("ix_trip_photos_user_id", "trip_photos", ["user_id"])

    # --- notifications
    op.create_table(
        "notifications",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("type", notification_type_enum, nullable=False, server_default="system"),
        sa.Column("title", sa.String(length=140), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("data", postgresql.JSONB(), nullable=False, server_default="{}"),
        sa.Column("is_read", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_notifications_user_id", "notifications", ["user_id"])
    op.create_index("ix_notifications_is_read", "notifications", ["is_read"])


def downgrade() -> None:
    op.drop_table("notifications")
    op.drop_table("trip_photos")
    op.drop_table("trip_members")
    op.drop_table("family_share_sessions")
    op.drop_table("bookings")
    op.drop_table("experiences")
    op.drop_table("guides")
    op.drop_table("saved_places")
    op.drop_table("password_reset_tokens")

    bind = op.get_bind()
    for enum_type in (group_role_enum, notification_type_enum, booking_type_enum, booking_status_enum):
        enum_type.drop(bind, checkfirst=True)
