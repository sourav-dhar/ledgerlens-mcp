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
    -- The request roles read the day's spend and add to it through this function only, so
    -- neither can lower or reset it: SECURITY DEFINER, with a fixed search path.
    CREATE FUNCTION ops.add_embedding_spend(spend_day date, spend_tokens bigint)
        RETURNS void LANGUAGE plpgsql SECURITY DEFINER
        SET search_path = pg_catalog, ops
    AS $$
    BEGIN
        IF spend_tokens < 0 THEN
            RAISE EXCEPTION 'embedding spend cannot be negative: %', spend_tokens;
        END IF;
        INSERT INTO ops.embedding_spend (day, tokens, requests)
        VALUES (spend_day, spend_tokens, 1)
        ON CONFLICT (day) DO UPDATE SET
            tokens = ops.embedding_spend.tokens + EXCLUDED.tokens,
            requests = ops.embedding_spend.requests + 1,
            updated_at = now();
    END
    $$;
    REVOKE ALL ON FUNCTION ops.add_embedding_spend(date, bigint) FROM PUBLIC;
    GRANT EXECUTE ON FUNCTION ops.add_embedding_spend(date, bigint) TO kosha_app, kosha_ingest;
    GRANT SELECT ON ops.embedding_spend TO kosha_app, kosha_ingest;
    """)


def downgrade() -> None:
    op.execute("""
    DROP FUNCTION ops.add_embedding_spend(date, bigint);
    DROP TABLE ops.embedding_spend;
    """)
