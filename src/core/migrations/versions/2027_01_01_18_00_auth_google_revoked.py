"""Who took our access away at Google has no refresh token."""

from alembic import op

revision = "2027_01_01_18_00"
down_revision = "2027_01_01_15_00"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Let it be empty."""
    op.execute("ALTER TABLE auth_google ALTER COLUMN refresh_token DROP NOT NULL")


def downgrade() -> None:
    """Nothing can stand in for those that are gone, so an empty text does."""
    op.execute("UPDATE auth_google SET refresh_token = '' WHERE refresh_token IS NULL")
    op.execute("ALTER TABLE auth_google ALTER COLUMN refresh_token SET NOT NULL")
