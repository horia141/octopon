"""How users sign in with Google."""

from alembic import op

revision = "2027_01_01_12_00"
down_revision = "2027_01_01_09_00"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Make the table. Those who are there already all signed up with a password."""
    op.execute(
        'ALTER TABLE "user" ADD COLUMN auth_sign_up_method VARCHAR '
        "NOT NULL DEFAULT 'local'"
    )
    op.execute('ALTER TABLE "user" ALTER COLUMN auth_sign_up_method DROP DEFAULT')
    op.execute(
        """
        CREATE TABLE auth_google (
            ref_id SERIAL NOT NULL,
            version INTEGER NOT NULL,
            archived BOOLEAN NOT NULL,
            created_time TIMESTAMP WITH TIME ZONE NOT NULL,
            last_modified_time TIMESTAMP WITH TIME ZONE NOT NULL,
            archived_time TIMESTAMP WITH TIME ZONE,
            archival_reason VARCHAR,
            user_ref_id INTEGER NOT NULL,
            subject_id VARCHAR NOT NULL,
            refresh_token VARCHAR NOT NULL,
            PRIMARY KEY (ref_id),
            FOREIGN KEY (user_ref_id) REFERENCES "user" (ref_id)
        )
        """
    )
    op.execute(
        """
        CREATE UNIQUE INDEX ix_auth_google_user_ref_id ON auth_google (user_ref_id)
        """
    )
    # An account at Google is one user's.
    op.execute(
        """
        CREATE UNIQUE INDEX ix_auth_google_subject_id ON auth_google (subject_id)
        """
    )


def downgrade() -> None:
    """Drop it."""
    op.execute("DROP TABLE auth_google")
    op.execute('ALTER TABLE "user" DROP COLUMN auth_sign_up_method')
