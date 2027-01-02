"""What an agent remembers is in a file next to what it said, and has no name."""

from alembic import op

revision = "2027_01_03_00_00"
down_revision = "2027_01_02_18_00"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Drop the name."""
    op.execute("ALTER TABLE run DROP COLUMN session_id")


def downgrade() -> None:
    """Have the name again, which nothing has."""
    op.execute("ALTER TABLE run ADD COLUMN session_id VARCHAR")
