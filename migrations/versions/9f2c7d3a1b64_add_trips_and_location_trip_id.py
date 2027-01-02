"""add trips and location trip_id

Revision ID: 9f2c7d3a1b64
Revises: b76d27d65d9e
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "9f2c7d3a1b64"
down_revision: Union[str, Sequence[str], None] = "b76d27d65d9e"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "trips",
        sa.Column("id", sa.Integer(), primary_key=True, index=True, autoincrement=True),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("trip_id", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("trip_id"),
    )

    with op.batch_alter_table("locations") as batch_op:
        batch_op.add_column(sa.Column("trip_id", sa.String(), nullable=True))
        batch_op.create_foreign_key(
            "fk_locations_trip_id_trips",
            "trips",
            ["trip_id"],
            ["trip_id"],
            ondelete="SET NULL",
        )


def downgrade() -> None:
    with op.batch_alter_table("locations") as batch_op:
        batch_op.drop_constraint("fk_locations_trip_id_trips", type_="foreignkey")
        batch_op.drop_column("trip_id")

    op.drop_table("trips")
