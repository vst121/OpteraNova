from sqlalchemy import create_engine as _create_engine
from contextlib import contextmanager
from sqlalchemy.orm import sessionmaker

def create_engine(database_url: str):
    return _create_engine(database_url, pool_pre_ping=True, future=True)

def create_session_factory(engine):
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

class PostgresUnitOfWork:
    """One shared SQLAlchemy session for an application operation."""
    def __init__(self, session_factory) -> None:
        self._factory = session_factory
        self.session = None

    def __enter__(self):
        self.session = self._factory()
        self.session.begin()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        try:
            if exc_type is None:
                self.session.commit()
            else:
                self.session.rollback()
        finally:
            self.session.close()
            self.session = None

    @contextmanager
    def transaction(self):
        with self:
            yield self

class UnitOfWorkSessionFactory:
    """Sessionmaker-compatible adapter that reuses the active UoW session."""
    def __init__(self, base_factory, unit_of_work: PostgresUnitOfWork) -> None:
        self._base = base_factory
        self._uow = unit_of_work

    @contextmanager
    def __call__(self):
        if self._uow.session is not None:
            yield self._uow.session
        else:
            with self._base() as session:
                yield session

    @contextmanager
    def begin(self):
        if self._uow.session is not None:
            yield self._uow.session
        else:
            with self._base.begin() as session:
                yield session
