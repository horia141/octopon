"""Nobody looks after all the users of an instance, so they have no role there."""

from alembic import op

revision = "2027_01_01_23_00"
down_revision = "2027_01_01_22_00"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Drop it. An account that an admin closed still says that it was an admin."""
    op.execute('ALTER TABLE "user" DROP COLUMN role')


def downgrade() -> None:
    """Add it again. Who was an admin is not known anymore, so it is the first one."""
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
