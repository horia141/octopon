"""Whether the email address of a user is theirs, and the codes that they are asked for."""

from alembic import op

revision = "2026_12_31_18_00"
down_revision = "2026_12_31_14_30"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Add both. Whoever is there already was never asked."""
    op.execute('ALTER TABLE "user" ADD COLUMN verified BOOLEAN NOT NULL DEFAULT true')
    op.execute('ALTER TABLE "user" ALTER COLUMN verified DROP DEFAULT')
    op.execute(
        """
        CREATE TABLE email_verification_attempt (
            ref_id SERIAL NOT NULL,
            version INTEGER NOT NULL,
            archived BOOLEAN NOT NULL,
            created_time TIMESTAMP WITH TIME ZONE NOT NULL,
            last_modified_time TIMESTAMP WITH TIME ZONE NOT NULL,
            archived_time TIMESTAMP WITH TIME ZONE,
            archival_reason VARCHAR,
            name VARCHAR(100) NOT NULL,
            user_ref_id INTEGER NOT NULL,
            code VARCHAR NOT NULL,
            expires_in_mins INTEGER NOT NULL,
            retries INTEGER NOT NULL,
            solved BOOLEAN NOT NULL,
            email_sent BOOLEAN NOT NULL,
            PRIMARY KEY (ref_id),
            FOREIGN KEY (user_ref_id) REFERENCES "user" (ref_id)
        )
        """
    )
    op.execute(
        """
        CREATE INDEX ix_email_verification_attempt_user_ref_id
            ON email_verification_attempt (user_ref_id)
        """
    )


def downgrade() -> None:
    """Drop them."""
    op.execute("DROP TABLE email_verification_attempt")
    op.execute('ALTER TABLE "user" DROP COLUMN verified')
