"""The organisations, and who is in them."""

from alembic import op

revision = "2026_12_31_21_00"
down_revision = "2026_12_31_18_00"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Make the tables for both."""
    op.execute(
        """
        CREATE TABLE organisation (
            ref_id SERIAL NOT NULL,
            version INTEGER NOT NULL,
            archived BOOLEAN NOT NULL,
            created_time TIMESTAMP WITH TIME ZONE NOT NULL,
            last_modified_time TIMESTAMP WITH TIME ZONE NOT NULL,
            archived_time TIMESTAMP WITH TIME ZONE,
            archival_reason VARCHAR,
            name VARCHAR(100) NOT NULL,
            PRIMARY KEY (ref_id)
        )
        """
    )
    op.execute(
        """
        CREATE TABLE membership (
            ref_id SERIAL NOT NULL,
            version INTEGER NOT NULL,
            archived BOOLEAN NOT NULL,
            created_time TIMESTAMP WITH TIME ZONE NOT NULL,
            last_modified_time TIMESTAMP WITH TIME ZONE NOT NULL,
            archived_time TIMESTAMP WITH TIME ZONE,
            archival_reason VARCHAR,
            name VARCHAR(100) NOT NULL,
            organisation_ref_id INTEGER NOT NULL,
            user_ref_id INTEGER NOT NULL,
            role VARCHAR NOT NULL,
            PRIMARY KEY (ref_id),
            FOREIGN KEY (organisation_ref_id) REFERENCES organisation (ref_id),
            FOREIGN KEY (user_ref_id) REFERENCES "user" (ref_id)
        )
        """
    )
    # Somebody is in an organisation once.
    op.execute(
        """
        CREATE UNIQUE INDEX ix_membership_organisation_ref_id_user_ref_id
            ON membership (organisation_ref_id, user_ref_id)
        """
    )
    op.execute(
        """
        CREATE INDEX ix_membership_user_ref_id ON membership (user_ref_id)
        """
    )


def downgrade() -> None:
    """Drop them."""
    op.execute("DROP TABLE membership")
    op.execute("DROP TABLE organisation")
