from sqlalchemy import event, text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from src.core.config import settings
from src.core.paths import UPLOAD_DIR
from src.db.models import Base

engine = create_async_engine(settings.database_url, echo=settings.debug)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


@event.listens_for(engine.sync_engine, "connect")
def _sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


async def get_db():
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def init_db():
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await conn.execute(
            text(
                """
                CREATE VIRTUAL TABLE IF NOT EXISTS knowledge_chunks_fts USING fts5(
                    content,
                    chunk_id UNINDEXED,
                    document_id UNINDEXED,
                    tokenize = 'unicode61'
                );
                """
            )
        )
        rows = await conn.execute(
            text("PRAGMA table_info(knowledge_documents)")
        )
        cols = {row[1] for row in rows.fetchall()}
        if "ingest_progress" not in cols:
            await conn.execute(
                text("ALTER TABLE knowledge_documents ADD COLUMN ingest_progress JSON")
            )


async def close_db():
    await engine.dispose()
