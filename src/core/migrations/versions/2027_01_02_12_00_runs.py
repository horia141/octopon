"""Agents work in runs.

What they say is in files. These are the runs, what they are told, which files there are, and which
program looks after which run.
"""

from alembic import op

revision = "2027_01_02_12_00"
down_revision = "2027_01_02_00_00"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Make the tables."""
    op.execute(
        """
        CREATE TABLE run (
            ref_id SERIAL NOT NULL,
            version INTEGER NOT NULL,
            archived BOOLEAN NOT NULL,
            created_time TIMESTAMP WITH TIME ZONE NOT NULL,
            last_modified_time TIMESTAMP WITH TIME ZONE NOT NULL,
            archived_time TIMESTAMP WITH TIME ZONE,
            archival_reason VARCHAR,
            use_case VARCHAR NOT NULL,
            status VARCHAR NOT NULL,
            context_str VARCHAR NOT NULL,
            brief VARCHAR,
            epoch INTEGER NOT NULL,
            has_worker BOOLEAN NOT NULL,
            lost_worker_count INTEGER NOT NULL,
            problem VARCHAR,
            session_id VARCHAR,
            cost_limit_usd FLOAT NOT NULL,
            cost_usd FLOAT NOT NULL,
            command_count INTEGER NOT NULL,
            PRIMARY KEY (ref_id)
        )
        """
    )
    # Only few are looked after at any time, and those are looked for all the time.
    op.execute(
        """
        CREATE INDEX ix_run_to_look_after ON run (last_modified_time, ref_id)
        WHERE has_worker OR status = 'queued'
        """
    )
    op.execute(
        """
        CREATE TABLE run_command (
            ref_id SERIAL NOT NULL,
            version INTEGER NOT NULL,
            archived BOOLEAN NOT NULL,
            created_time TIMESTAMP WITH TIME ZONE NOT NULL,
            last_modified_time TIMESTAMP WITH TIME ZONE NOT NULL,
            archived_time TIMESTAMP WITH TIME ZONE,
            archival_reason VARCHAR,
            name VARCHAR(100) NOT NULL,
            run_ref_id INTEGER NOT NULL,
            number INTEGER NOT NULL,
            user_ref_id INTEGER NOT NULL,
            kind VARCHAR NOT NULL,
            text VARCHAR NOT NULL,
            question_id VARCHAR,
            status VARCHAR NOT NULL,
            PRIMARY KEY (ref_id),
            FOREIGN KEY (run_ref_id) REFERENCES run (ref_id)
        )
        """
    )
    op.execute(
        """
        CREATE UNIQUE INDEX ix_run_command_run_ref_id_number
        ON run_command (run_ref_id, number)
        """
    )
    op.execute(
        """
        CREATE TABLE run_segment (
            run_ref_id INTEGER NOT NULL,
            epoch INTEGER NOT NULL,
            first_seq BIGINT NOT NULL,
            last_seq BIGINT NOT NULL,
            object_key VARCHAR NOT NULL,
            PRIMARY KEY (run_ref_id, epoch, first_seq),
            FOREIGN KEY (run_ref_id) REFERENCES run (ref_id)
        )
        """
    )
    op.execute(
        """
        CREATE TABLE run_lease (
            run_ref_id INTEGER NOT NULL,
            keeper VARCHAR NOT NULL,
            until TIMESTAMP WITH TIME ZONE NOT NULL,
            PRIMARY KEY (run_ref_id),
            FOREIGN KEY (run_ref_id) REFERENCES run (ref_id)
        )
        """
    )


def downgrade() -> None:
    """Drop them. The files stay where they are."""
    op.execute("DROP TABLE run_lease")
    op.execute("DROP TABLE run_segment")
    op.execute("DROP TABLE run_command")
    op.execute("DROP TABLE run")
