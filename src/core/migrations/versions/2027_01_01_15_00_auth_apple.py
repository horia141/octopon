"""How users sign in with Apple."""

from alembic import op

revision = "2027_01_01_15_00"
down_revision = "2027_01_01_12_00"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Make the table."""
    op.execute(
        """
        CREATE TABLE auth_apple (
            ref_id SERIAL NOT NULL,
            version INTEGER NOT NULL,
            archived BOOLEAN NOT NULL,
            created_time TIMESTAMP WITH TIME ZONE NOT NULL,
            last_modified_time TIMESTAMP WITH TIME ZONE NOT NULL,
            archived_time TIMESTAMP WITH TIME ZONE,
            archival_reason VARCHAR,
            user_ref_id INTEGER NOT NULL,
            subject_id VARCHAR NOT NULL,
            refresh_token VARCHAR,
            PRIMARY KEY (ref_id),
            FOREIGN KEY (user_ref_id) REFERENCES "user" (ref_id)
        )
        """
    )
    op.execute(
        """
        CREATE UNIQUE INDEX ix_auth_apple_user_ref_id ON auth_apple (user_ref_id)
        """
    )
    # An account at Apple is one user's.
    op.execute(
        """
        CREATE UNIQUE INDEX ix_auth_apple_subject_id ON auth_apple (subject_id)
        """
    )


def downgrade() -> None:
    """Drop it."""
    op.execute("DROP TABLE auth_apple")
