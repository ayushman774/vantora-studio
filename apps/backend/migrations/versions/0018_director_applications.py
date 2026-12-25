"""Store Director approval receipts in the same transaction as new shots."""
from alembic import op
import sqlalchemy as sa

revision = "0018_director_applications"
down_revision = "0017_visual_layer_keyframes"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "director_applications",
        sa.Column("episode_id", sa.String(36), sa.ForeignKey("episodes.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("idempotency_key", sa.String(128), primary_key=True),
        sa.Column("request_digest", sa.String(64), nullable=False),
        sa.Column("result_json", sa.Text(), nullable=False),
    )


def downgrade():
    op.drop_table("director_applications")
