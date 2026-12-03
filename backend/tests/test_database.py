from app.api import deps
from app.db.session import check_foreign_keys


def test_database_foreign_keys_are_enabled():
    assert check_foreign_keys() is True


def test_get_db_closes_session_when_generator_finishes(monkeypatch):
    class FakeSession:
        def __init__(self):
            self.closed = False

        def close(self):
            self.closed = True

    fake_session = FakeSession()
    monkeypatch.setattr(deps, "SessionLocal", lambda: fake_session)

    generator = deps.get_db()

    yielded_session = next(generator)
    assert yielded_session is fake_session
    assert fake_session.closed is False

    generator.close()

    assert fake_session.closed is True
