"""table utilisateurs

Revision ID: 7c1e4a9b2d30
Revises: cfef70c68c5c
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "7c1e4a9b2d30"
down_revision: Union[str, None] = "cfef70c68c5c"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "utilisateurs",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("email", sa.String(length=150), nullable=False),
        sa.Column("mot_de_passe_hash", sa.String(length=255), nullable=False),
        sa.Column(
            "role",
            sa.Enum("GESTIONNAIRE", "LIVREUR", "CLIENT", name="role_utilisateur"),
            nullable=False,
        ),
        sa.Column("date_creation", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("id_livreur", sa.Integer(), nullable=True),
        sa.Column("id_client_expediteur", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(["id_livreur"], ["livreurs.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["id_client_expediteur"], ["clients_expediteurs.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
        sa.UniqueConstraint("id_livreur"),
        sa.UniqueConstraint("id_client_expediteur"),
    )


def downgrade() -> None:
    op.drop_table("utilisateurs")
    # Sans cette ligne, un downgrade suivi d'un upgrade échoue (le type existe déjà)
    sa.Enum(name="role_utilisateur").drop(op.get_bind(), checkfirst=True)
