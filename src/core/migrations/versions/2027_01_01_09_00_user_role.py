"""What each user may do on the instance."""

from alembic import op

revision = "2027_01_01_09_00"
down_revision = "2027_01_01_06_00"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Add it. Of those who are there already, the first one is the admin."""
    op.execute(
        "ALTER TABLE \"user\" ADD COLUMN role VARCHAR NOT NULL DEFAULT 'standard'"
    )
    op.execute('ALTER TABLE "user" ALTER COLUMN role DROP DEFAULT')
    op.execute(
        """
        UPDATE "user" SET role = 'admin'
        WHERE ref_id = (SELECT min(ref_id) FROM "user" WHERE NOT archived)
        """
    )


def downgrade() -> None:
    """Drop it."""
    op.execute('ALTER TABLE "user" DROP COLUMN role')
