"""The connection pool and the unit of work: the only place a transaction is opened."""

from collections.abc import AsyncGenerator
from contextlib import AbstractAsyncContextManager, AsyncExitStack, asynccontextmanager
from typing import Self

import psycopg
from psycopg import AsyncConnection
from psycopg.rows import DictRow, dict_row
from psycopg_pool import AsyncConnectionPool, PoolTimeout

from core_api.budget import MARGIN_S, is_spent, request_deadline, statement_timeout_ms
from core_api.db.rls import CONTEXT_SQL, Caller, context_params
from core_api.errors import DeadlineExceededError
from core_api.settings import Settings

type Connection = AsyncConnection[DictRow]


async def _configure(conn: Connection) -> None:
    # Autocommit: transactions are opened explicitly by ``unit_of_work``, so a connection
    # never sits idle in a transaction between requests.
    await conn.set_autocommit(True)


async def _check(conn: Connection) -> None:
    # A Lambda instance can sleep for minutes between requests; a pooled connection is
    # probed before it is handed out, and a dead one is replaced rather than failing.
    await conn.execute("SELECT 1")


class Database:
    """A small pool (Lambda serves one request per instance) and its units of work."""

    def __init__(
        self,
        pool: AsyncConnectionPool[Connection],
        *,
        role: str,
        statement_timeout_ms: int,
    ) -> None:
        self._pool = pool
        self._role = role
        self._statement_timeout_ms = statement_timeout_ms

    @classmethod
    def from_settings(cls, settings: Settings) -> Self:
        if settings.database_url is None:
            msg = "DATABASE_URL is not set"
            raise ValueError(msg)
        pool = AsyncConnectionPool(
            settings.database_url.get_secret_value(),
            connection_class=AsyncConnection[DictRow],
            kwargs={"row_factory": dict_row, "connect_timeout": 5},
            configure=_configure,
            check=_check,
            min_size=0,
            max_size=settings.db_pool_max_size,
            timeout=settings.db_pool_timeout_s,
            open=False,
            name="core-api",
        )
        return cls(
            pool,
            role=settings.db_role,
            statement_timeout_ms=settings.db_statement_timeout_ms,
        )

    async def open(self) -> None:
        """Start the pool without connecting: the first request connects (``min_size=0``)."""
        await self._pool.open(wait=False)

    async def close(self) -> None:
        await self._pool.close()

    def connection(self) -> AbstractAsyncContextManager[Connection]:
        """A pooled connection with no role or caller set, for the embeddings spend ledger,
        which sets its own role in each transaction."""
        return self._pool.connection()

    @asynccontextmanager
    async def unit_of_work(
        self, caller: Caller, *, read_only: bool = False
    ) -> AsyncGenerator[Connection]:
        """One transaction as the application role, carrying the caller's context.

        Commits when the block exits normally and rolls back when it raises. Read-only
        work runs in a ``READ ONLY`` transaction, so a read route cannot write by mistake.

        A request deadline governs the whole unit. A spent one takes no connection; the wait
        for a connection ends with the deadline (a wait cut short by it is a deadline error,
        not an exhausted pool); and the statement timeout, measured once the connection is
        in hand, is the configured cap or what the deadline then leaves less the response
        margin, whichever is shorter, so pool wait and connect time count against the budget.
        """
        deadline = request_deadline.get()
        wait_s = self._pool.timeout
        if deadline is not None:
            if is_spent(deadline):
                raise DeadlineExceededError("the request deadline has passed")
            wait_s = min(wait_s, deadline.remaining() - MARGIN_S)
        async with AsyncExitStack() as stack:
            try:
                conn = await stack.enter_async_context(self._pool.connection(timeout=wait_s))
            except PoolTimeout:
                if deadline is not None and wait_s < self._pool.timeout:
                    raise DeadlineExceededError(
                        "the request deadline passed waiting for a connection"
                    ) from None
                raise
            await stack.enter_async_context(conn.transaction())
            timeout_ms = self._statement_timeout_ms
            if deadline is not None:
                timeout_ms = statement_timeout_ms(deadline, cap_ms=timeout_ms)
            await conn.execute(
                CONTEXT_SQL,
                context_params(
                    caller,
                    role=self._role,
                    read_only=read_only,
                    statement_timeout_ms=timeout_ms,
                ),
            )
            yield conn

    async def schema_revision(self) -> str | None:
        """The applied Alembic revision, or ``None`` when the database cannot be reached."""
        try:
            async with self._pool.connection() as conn:
                cursor = await conn.execute("SELECT version_num FROM public.alembic_version")
                row = await cursor.fetchone()
        except psycopg.Error:
            return None
        return None if row is None else str(row["version_num"])
