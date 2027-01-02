"""Apps have source, which is made from a template.

Those that are there already get that of the template Empty. Like a new app where something went
wrong, they are not ready until the job that finishes apps has made it.
"""

from alembic import op

revision = "2027_01_02_00_00"
down_revision = "2027_01_01_23_00"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Add what an app knows of its source."""
    op.execute("ALTER TABLE app ADD COLUMN status VARCHAR")
    op.execute("ALTER TABLE app ADD COLUMN template VARCHAR")
    op.execute("ALTER TABLE app ADD COLUMN template_version VARCHAR")
    op.execute("ALTER TABLE app ADD COLUMN source_key VARCHAR")
    op.execute(
        """
        UPDATE app SET
            status = 'creating',
            template = 'empty',
            template_version = '0.4.0',
            source_key = gen_random_uuid()::text
        """
    )
    op.execute(
        """
        ALTER TABLE app
            ALTER COLUMN status SET NOT NULL,
            ALTER COLUMN template SET NOT NULL,
            ALTER COLUMN template_version SET NOT NULL,
            ALTER COLUMN source_key SET NOT NULL,
            ADD CONSTRAINT uq_app_source_key UNIQUE (source_key)
        """
    )


def downgrade() -> None:
    """Drop it again. The sources themselves stay where they are."""
    op.execute(
        """
        ALTER TABLE app
            DROP COLUMN status,
            DROP COLUMN template,
            DROP COLUMN template_version,
            DROP COLUMN source_key
        """
    )
