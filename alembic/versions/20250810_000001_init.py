from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "20250810_000001_init"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "buildings",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("address", sa.String(length=255), nullable=False, unique=True),
        sa.Column("latitude", sa.Float(), nullable=False),
        sa.Column("longitude", sa.Float(), nullable=False),
    )

    op.create_table(
        "activities",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("parent_id", sa.Integer(), sa.ForeignKey("activities.id", ondelete="SET NULL")),
        sa.Column("level", sa.Integer(), nullable=False, server_default="1"),
        sa.UniqueConstraint("name", "parent_id", name="uq_activity_name_parent"),
        sa.CheckConstraint("level >= 1 AND level <= 3", name="ck_activity_level_range"),
    )

    op.create_table(
        "organizations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=255), nullable=False, unique=True),
        sa.Column("building_id", sa.Integer(), sa.ForeignKey("buildings.id", ondelete="RESTRICT"), nullable=False),
    )

    op.create_table(
        "organization_phones",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("organization_id", sa.Integer(), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("phone_number", sa.String(length=50), nullable=False),
        sa.UniqueConstraint("organization_id", "phone_number", name="uq_org_phone"),
    )

    op.create_table(
        "organization_activities",
        sa.Column("organization_id", sa.Integer(), sa.ForeignKey("organizations.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("activity_id", sa.Integer(), sa.ForeignKey("activities.id", ondelete="CASCADE"), primary_key=True),
        sa.UniqueConstraint("organization_id", "activity_id", name="uq_org_activity"),
    )


def downgrade() -> None:
    op.drop_table("organization_activities")
    op.drop_table("organization_phones")
    op.drop_table("organizations")
    op.drop_table("activities")
    op.drop_table("buildings") 