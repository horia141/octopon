"""How ThoughtForge looks for each user."""

from alembic import op

revision = "2027_01_01_06_00"
down_revision = "2027_01_01_00_00"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Make the table. Whoever is there already gets what somebody new starts with."""
    op.execute(
        """
        CREATE TABLE web_ui_settings (
            ref_id SERIAL NOT NULL,
            version INTEGER NOT NULL,
            archived BOOLEAN NOT NULL,
            created_time TIMESTAMP WITH TIME ZONE NOT NULL,
            last_modified_time TIMESTAMP WITH TIME ZONE NOT NULL,
            archived_time TIMESTAMP WITH TIME ZONE,
            archival_reason VARCHAR,
            user_ref_id INTEGER NOT NULL,
            color_scheme VARCHAR NOT NULL,
            use_expanded_rail BOOLEAN NOT NULL,
            PRIMARY KEY (ref_id),
            FOREIGN KEY (user_ref_id) REFERENCES "user" (ref_id)
        )
        """
    )
    op.execute(
        """
        CREATE UNIQUE INDEX ix_web_ui_settings_user_ref_id
            ON web_ui_settings (user_ref_id)
        """
    )
    op.execute(
        """
        INSERT INTO web_ui_settings (
            version, archived, created_time, last_modified_time, user_ref_id,
            color_scheme, use_expanded_rail
        )
        SELECT 1, false, created_time, created_time, ref_id, 'system', false
        FROM "user"
        """
    )


def downgrade() -> None:
    """Drop it."""
    op.execute("DROP TABLE web_ui_settings")
