"""Agents change apps in quick edits.

What is said and done in one is in its run, and the files are in the source of the app.
"""

from alembic import op

revision = "2027_01_02_18_00"
down_revision = "2027_01_02_12_00"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Make the table."""
    op.execute(
        """
        CREATE TABLE quick_edit (
            ref_id SERIAL NOT NULL,
            version INTEGER NOT NULL,
            archived BOOLEAN NOT NULL,
            created_time TIMESTAMP WITH TIME ZONE NOT NULL,
            last_modified_time TIMESTAMP WITH TIME ZONE NOT NULL,
            archived_time TIMESTAMP WITH TIME ZONE,
            archival_reason VARCHAR,
            name VARCHAR(100) NOT NULL,
            organisation_ref_id INTEGER NOT NULL,
            app_ref_id INTEGER NOT NULL,
            run_ref_id INTEGER NOT NULL,
            started_by_user_ref_id INTEGER NOT NULL,
            wish VARCHAR NOT NULL,
            stage VARCHAR NOT NULL,
            based_on VARCHAR NOT NULL,
            has_changes BOOLEAN NOT NULL,
            change_id VARCHAR,
            PRIMARY KEY (ref_id),
            FOREIGN KEY (organisation_ref_id) REFERENCES organisation (ref_id)
        )
        """
    )
    op.execute("CREATE INDEX ix_quick_edit_app_ref_id ON quick_edit (app_ref_id)")
    # An app has one that is not over at a time. What starts one looks first, so this only
    # matters if that has a mistake.
    op.execute(
        """
        CREATE UNIQUE INDEX ix_quick_edit_open ON quick_edit (app_ref_id)
        WHERE stage IN ('open', 'accepting')
        """
    )


def downgrade() -> None:
    """Drop it. Their files stay on branches, and what was said in them in runs."""
    op.execute("DROP TABLE quick_edit")
