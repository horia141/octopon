"""The users, and how they sign in."""

from alembic import op

revision = "2026_12_31_14_30"
down_revision = "2026_12_30_18_00"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Make the tables for the users, their passwords and their recovery tokens."""
    op.execute(
        """
        CREATE TABLE "user" (
            ref_id SERIAL NOT NULL,
            version INTEGER NOT NULL,
            archived BOOLEAN NOT NULL,
            created_time TIMESTAMP WITH TIME ZONE NOT NULL,
            last_modified_time TIMESTAMP WITH TIME ZONE NOT NULL,
            archived_time TIMESTAMP WITH TIME ZONE,
            archival_reason VARCHAR,
            email_address VARCHAR NOT NULL,
            name VARCHAR(100) NOT NULL,
            timezone VARCHAR NOT NULL,
            PRIMARY KEY (ref_id)
        )
        """
    )
    # An address is one person's, in capitals or not.
    op.execute(
        """
        CREATE UNIQUE INDEX ix_user_email_address ON "user" (lower(email_address))
        """
    )
    op.execute(
        """
        CREATE TABLE auth_local (
            ref_id SERIAL NOT NULL,
            version INTEGER NOT NULL,
            archived BOOLEAN NOT NULL,
            created_time TIMESTAMP WITH TIME ZONE NOT NULL,
            last_modified_time TIMESTAMP WITH TIME ZONE NOT NULL,
            archived_time TIMESTAMP WITH TIME ZONE,
            archival_reason VARCHAR,
            user_ref_id INTEGER NOT NULL,
            password_hash VARCHAR NOT NULL,
            PRIMARY KEY (ref_id),
            FOREIGN KEY (user_ref_id) REFERENCES "user" (ref_id)
        )
        """
    )
    op.execute(
        """
        CREATE UNIQUE INDEX ix_auth_local_user_ref_id ON auth_local (user_ref_id)
        """
    )
    op.execute(
        """
        CREATE TABLE recovery_token (
            ref_id SERIAL NOT NULL,
            version INTEGER NOT NULL,
            archived BOOLEAN NOT NULL,
            created_time TIMESTAMP WITH TIME ZONE NOT NULL,
            last_modified_time TIMESTAMP WITH TIME ZONE NOT NULL,
            archived_time TIMESTAMP WITH TIME ZONE,
            archival_reason VARCHAR,
            auth_local_ref_id INTEGER NOT NULL,
            recovery_token_hash VARCHAR NOT NULL,
            PRIMARY KEY (ref_id),
            FOREIGN KEY (auth_local_ref_id) REFERENCES auth_local (ref_id)
        )
        """
    )
    op.execute(
        """
        CREATE UNIQUE INDEX ix_recovery_token_auth_local_ref_id
            ON recovery_token (auth_local_ref_id)
        """
    )


def downgrade() -> None:
    """Drop them."""
    op.execute("DROP TABLE recovery_token")
    op.execute("DROP TABLE auth_local")
    op.execute('DROP TABLE "user"')
