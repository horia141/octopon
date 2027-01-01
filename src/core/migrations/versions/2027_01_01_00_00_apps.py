"""The apps of the organisations."""

from alembic import op

revision = "2027_01_01_00_00"
down_revision = "2026_12_31_23_00"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Make the table."""
    op.execute(
        """
        CREATE TABLE app (
            ref_id SERIAL NOT NULL,
            version INTEGER NOT NULL,
            archived BOOLEAN NOT NULL,
            created_time TIMESTAMP WITH TIME ZONE NOT NULL,
            last_modified_time TIMESTAMP WITH TIME ZONE NOT NULL,
            archived_time TIMESTAMP WITH TIME ZONE,
            archival_reason VARCHAR,
            name VARCHAR(100) NOT NULL,
            organisation_ref_id INTEGER NOT NULL,
            description VARCHAR,
            PRIMARY KEY (ref_id),
            FOREIGN KEY (organisation_ref_id) REFERENCES organisation (ref_id)
        )
        """
    )
    op.execute("CREATE INDEX ix_app_organisation_ref_id ON app (organisation_ref_id)")


def downgrade() -> None:
    """Drop it."""
    op.execute("DROP TABLE app")
