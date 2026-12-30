"""The log of everything that was changed, which the framework keeps."""

from alembic import op

revision = "2026_12_30_18_00"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Make the tables for the use cases that ran, and what they did to each entity."""
    op.execute(
        """
        CREATE TABLE mutation_invocation_record (
            trace_id VARCHAR NOT NULL,
            mutation_id VARCHAR NOT NULL,
            timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
            context_str VARCHAR NOT NULL,
            name VARCHAR NOT NULL,
            source VARCHAR NOT NULL,
            args JSONB NOT NULL,
            result VARCHAR NOT NULL,
            error_str VARCHAR,
            PRIMARY KEY (trace_id, mutation_id, timestamp, context_str, name)
        )
        """
    )
    op.execute(
        """
        CREATE INDEX ix_mutation_invocation_record_context_str_timestamp
            ON mutation_invocation_record (context_str, timestamp)
        """
    )
    op.execute(
        """
        CREATE TABLE mutation_entity_event (
            entity_type VARCHAR(48) NOT NULL,
            entity_ref_id INTEGER NOT NULL,
            entity_version INTEGER NOT NULL,
            kind VARCHAR(16) NOT NULL,
            name VARCHAR(128) NOT NULL,
            trace_id VARCHAR(64) NOT NULL,
            mutation_id VARCHAR(64) NOT NULL,
            timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
            session_index INTEGER NOT NULL,
            source VARCHAR(128) NOT NULL,
            context_str VARCHAR(128) NOT NULL,
            data JSONB NOT NULL,
            PRIMARY KEY (
                entity_type, entity_ref_id, entity_version, kind, name, trace_id,
                mutation_id, timestamp, session_index
            )
        )
        """
    )
    op.execute(
        """
        CREATE UNIQUE INDEX uq_mutation_entity_event_by_entity_and_session
            ON mutation_entity_event (
                entity_type, entity_ref_id, name, timestamp, session_index
            )
        """
    )
    op.execute(
        """
        CREATE INDEX ix_mutation_entity_event_mutation_id
            ON mutation_entity_event (mutation_id)
        """
    )


def downgrade() -> None:
    """Drop them, and the log with them."""
    op.execute("DROP TABLE mutation_entity_event")
    op.execute("DROP TABLE mutation_invocation_record")
