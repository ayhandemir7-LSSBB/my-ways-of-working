"""The database: SQLite on your own computer and in tests, Postgres on Neon when the app is online. The same code for both.

Settings: DATABASE_URL, for example sqlite:///private/app.db or the address that Neon shows.
Put it to use: into backend/, and "sqlalchemy" and "psycopg[binary]" with their versions into requirements.txt.

    engine = connect()
    with Session(engine) as session, session.begin():   # saves at the end, or nothing at all when something fails
        session.add(Entry(day=dt.date.today(), name="Coffee", amount=Decimal("3.20")))
"""
import datetime as dt
import os
from decimal import Decimal

from sqlalchemy import Numeric, String, create_engine, func, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column
from sqlalchemy.types import TypeDecorator


class Exact(TypeDecorator):
    """Money without rounding errors. SQLite has no exact numbers, so there it is kept as text."""
    impl, cache_ok = Numeric, True

    def load_dialect_impl(self, dialect):
        return dialect.type_descriptor(String() if dialect.name == "sqlite" else Numeric())

    def process_bind_param(self, value, dialect):
        return str(value) if value is not None and dialect.name == "sqlite" else value

    def process_result_value(self, value, dialect):
        return None if value is None else Decimal(value)


class Table(DeclarativeBase):
    # The number of a deleted line is never given out again. Else a second window that still shows the old line deletes a new one
    __table_args__ = {"sqlite_autoincrement": True}


class Entry(Table):
    """An example. Change it to what the app needs."""
    __tablename__ = "entries"
    id: Mapped[int] = mapped_column(primary_key=True)
    day: Mapped[dt.date] = mapped_column(index=True)
    name: Mapped[str] = mapped_column(String(80))
    amount: Mapped[Decimal] = mapped_column(Exact)
    created: Mapped[dt.datetime] = mapped_column(server_default=func.now())


def connect(address=None):
    """Opens the database and creates the tables that are missing. It never changes a table that is there."""
    address = (address or os.environ["DATABASE_URL"]).replace("postgres://", "postgresql://", 1).replace("postgresql://", "postgresql+psycopg://", 1)
    # Neon sleeps when nobody uses it. Ask before each use whether the connection is still alive
    engine = create_engine(address, pool_pre_ping=True, pool_size=2, max_overflow=2) if "sqlite" not in address else create_engine(address)
    Table.metadata.create_all(engine)
    return engine


def total(session, day):
    """Add money up in Python, never in SQL: in SQLite it is text."""
    return sum(session.scalars(select(Entry.amount).where(Entry.day == day)), Decimal(0))
