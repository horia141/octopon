"""The invites to an organisation."""

from alembic import op

revision = "2026_12_31_23_00"
down_revision = "2026_12_31_21_00"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Make the table."""
    op.execute(
        """
        CREATE TABLE invite (
            ref_id SERIAL NOT NULL,
            version INTEGER NOT NULL,
            archived BOOLEAN NOT NULL,
            created_time TIMESTAMP WITH TIME ZONE NOT NULL,
            last_modified_time TIMESTAMP WITH TIME ZONE NOT NULL,
            archived_time TIMESTAMP WITH TIME ZONE,
            archival_reason VARCHAR,
            name VARCHAR(100) NOT NULL,
            organisation_ref_id INTEGER NOT NULL,
            external_id VARCHAR NOT NULL,
            email_address VARCHAR NOT NULL,
            role VARCHAR NOT NULL,
            note VARCHAR,
            invited_by_user_ref_id INTEGER NOT NULL,
            expires_time TIMESTAMP WITH TIME ZONE NOT NULL,
            used_by_user_ref_id INTEGER,
            PRIMARY KEY (ref_id),
            FOREIGN KEY (organisation_ref_id) REFERENCES organisation (ref_id)
        )
        """
    )
    op.execute("CREATE UNIQUE INDEX ix_invite_external_id ON invite (external_id)")
    op.execute(
        "CREATE INDEX ix_invite_organisation_ref_id ON invite (organisation_ref_id)"
    )


def downgrade() -> None:
    """Drop it."""
    op.execute("DROP TABLE invite")
