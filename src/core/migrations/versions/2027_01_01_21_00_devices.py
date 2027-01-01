"""The devices that a user uses ThoughtForge on. Each registers the next time it is used."""

from alembic import op

revision = "2027_01_01_21_00"
down_revision = "2027_01_01_18_00"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Make the table."""
    op.execute(
        """
        CREATE TABLE device (
            ref_id SERIAL NOT NULL,
            version INTEGER NOT NULL,
            archived BOOLEAN NOT NULL,
            created_time TIMESTAMP WITH TIME ZONE NOT NULL,
            last_modified_time TIMESTAMP WITH TIME ZONE NOT NULL,
            archived_time TIMESTAMP WITH TIME ZONE,
            archival_reason VARCHAR,
            user_ref_id INTEGER NOT NULL,
            name VARCHAR(100) NOT NULL,
            has_chosen_name BOOLEAN NOT NULL,
            device_id VARCHAR NOT NULL,
            app_shell VARCHAR NOT NULL,
            app_platform VARCHAR NOT NULL,
            app_distribution VARCHAR NOT NULL,
            app_version VARCHAR NOT NULL,
            last_seen_on DATE NOT NULL,
            PRIMARY KEY (ref_id),
            FOREIGN KEY (user_ref_id) REFERENCES "user" (ref_id)
        )
        """
    )
    # A browser is there once for each user.
    op.execute(
        """
        CREATE UNIQUE INDEX ix_device_user_ref_id_device_id
        ON device (user_ref_id, device_id)
        """
    )


def downgrade() -> None:
    """Drop it."""
    op.execute("DROP TABLE device")
