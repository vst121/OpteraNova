"""create initial OpteraNova persistence tables

Revision ID: 0001_initial
"""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table(
        "opteranova_records",
        sa.Column("record_type", sa.String(40), nullable=False),
        sa.Column("record_id", sa.String(255), nullable=False),
        sa.Column("assessment_id", sa.String(255), nullable=True),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.PrimaryKeyConstraint("record_type", "record_id"),
    )
    op.create_index("ix_opteranova_records_assessment_id", "opteranova_records", ["assessment_id"])
    op.create_table(
        "opteranova_sources",
        sa.Column("id", sa.String(255), nullable=False),
        sa.Column("assessment_id", sa.String(255), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_opteranova_sources_assessment_id", "opteranova_sources", ["assessment_id"])

def downgrade() -> None:
    op.drop_index("ix_opteranova_sources_assessment_id", table_name="opteranova_sources")
    op.drop_table("opteranova_sources")
    op.drop_index("ix_opteranova_records_assessment_id", table_name="opteranova_records")
    op.drop_table("opteranova_records")
