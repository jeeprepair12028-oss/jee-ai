import asyncio

import httpx
import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.deps import get_db
from app.db.session import Base
from app.main import app
from app.models import Chapter, Subject, Topic


@pytest.fixture
def test_environment():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, record):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    missing_override = object()
    previous_override = app.dependency_overrides.get(get_db, missing_override)

    app.dependency_overrides[get_db] = override_get_db

    async def request(method, path, **kwargs):
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            return await client.request(method, path, **kwargs)

    environment = {
        "request": lambda method, path, **kwargs: asyncio.run(
            request(method, path, **kwargs)
        ),
        "session": TestingSessionLocal,
    }

    try:
        yield environment
    finally:
        if previous_override is missing_override:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous_override

        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture
def sample_topic(test_environment):
    db = test_environment["session"]()

    try:
        subject = Subject(
            code="PHY",
            name="Physics",
        )
        db.add(subject)
        db.flush()

        chapter = Chapter(
            subject_id=subject.id,
            code="WPE",
            name="Work Power Energy",
        )
        db.add(chapter)
        db.flush()

        topic = Topic(
            chapter_id=chapter.id,
            code="WET",
            name="Work Energy Theorem",
        )
        db.add(topic)
        db.commit()

        return topic.id
    finally:
        db.close()
