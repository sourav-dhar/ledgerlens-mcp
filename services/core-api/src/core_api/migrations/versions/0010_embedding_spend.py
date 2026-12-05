"""The daily OpenAI embedding spend, shared by every instance that embeds.

Revision ID: 0010
Revises: 0009
"""

from alembic import op

revision: str = "0010"
down_revision: str | None = "0009"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.execute("""
    -- One row per UTC day. core-api (query embeddings) and the ingest worker (chunk
    -- embeddings) add the tokens each OpenAI answer reports, with an upsert, and refuse to
    -- call once the day's cap would be passed (resilience LLD §6 layer 6).
    CREATE TABLE ops.embedding_spend (
        day date PRIMARY KEY,
        tokens bigint NOT NULL DEFAULT 0 CHECK (tokens >= 0),
        requests bigint NOT NULL DEFAULT 0 CHECK (requests >= 0),
        updated_at timestamptz NOT NULL DEFAULT now()
    );
    GRANT SELECT, INSERT, UPDATE ON ops.embedding_spend TO kosha_app, kosha_ingest;
    """)


def downgrade() -> None:
    op.execute("DROP TABLE ops.embedding_spend")
