"""The ingestion role: the only one that writes the knowledge base.

Revision ID: 0009
Revises: 0008
"""

from alembic import op

revision: str = "0009"
down_revision: str | None = "0008"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.execute("""
    -- The ingest worker runs as kosha_ingest, as core-api runs as kosha_app: login roles are
    -- granted it at deploy time, it owns nothing, and it can only do what is granted here.
    -- kosha_app keeps SELECT alone, so a bug in the API cannot change the corpus.
    DO $$
    BEGIN
        IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'kosha_ingest') THEN
            CREATE ROLE kosha_ingest NOLOGIN;
        END IF;
    END
    $$;
    GRANT USAGE ON SCHEMA kosha, kb, ops TO kosha_ingest;
    GRANT SELECT, INSERT, UPDATE ON kb.documents TO kosha_ingest;
    -- A changed file replaces its chunks, so chunks may be deleted; documents never are.
    GRANT SELECT, INSERT, UPDATE, DELETE ON kb.chunks TO kosha_ingest;
    -- Duplicate SQS deliveries are skipped through the consumer dedupe table (revision 0008).
    GRANT SELECT, INSERT ON ops.processed_events TO kosha_ingest;

    -- Row-level security is forced on both tables; ingestion writes every classification,
    -- so its policies do not filter. The caller-ceiling policies for kosha_app stand.
    CREATE POLICY documents_ingest ON kb.documents FOR ALL TO kosha_ingest
        USING (true) WITH CHECK (true);
    CREATE POLICY chunks_ingest ON kb.chunks FOR ALL TO kosha_ingest
        USING (true) WITH CHECK (true);
    """)


def downgrade() -> None:
    op.execute("""
    DROP POLICY chunks_ingest ON kb.chunks;
    DROP POLICY documents_ingest ON kb.documents;
    REVOKE ALL ON ops.processed_events FROM kosha_ingest;
    REVOKE ALL ON kb.chunks, kb.documents FROM kosha_ingest;
    REVOKE USAGE ON SCHEMA kosha, kb, ops FROM kosha_ingest;
    """)
