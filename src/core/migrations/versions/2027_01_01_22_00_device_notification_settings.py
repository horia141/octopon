"""Which devices get notifications, and where. None does until it is turned on there."""

from alembic import op

revision = "2027_01_01_22_00"
down_revision = "2027_01_01_21_00"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Make the table."""
    op.execute(
        """
        CREATE TABLE device_notification_settings (
            device_ref_id INTEGER NOT NULL,
            user_ref_id INTEGER NOT NULL,
            is_on BOOLEAN NOT NULL,
            push_address VARCHAR,
            created_time TIMESTAMP WITH TIME ZONE NOT NULL,
            last_modified_time TIMESTAMP WITH TIME ZONE NOT NULL,
            PRIMARY KEY (device_ref_id),
            FOREIGN KEY (device_ref_id) REFERENCES device (ref_id),
            FOREIGN KEY (user_ref_id) REFERENCES "user" (ref_id)
        )
        """
    )
    op.execute(
        """
        CREATE INDEX ix_device_notification_settings_user_ref_id
        ON device_notification_settings (user_ref_id)
        """
    )
    op.execute(
        """
        CREATE INDEX ix_device_notification_settings_push_address
        ON device_notification_settings (push_address)
        """
    )


def downgrade() -> None:
    """Drop it."""
    op.execute("DROP TABLE device_notification_settings")
