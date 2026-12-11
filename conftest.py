import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import create_app
from app.models import Customer, Recipient


@pytest.fixture()
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)
    with TestingSession() as db:
        db.add_all([
            Customer(id=1, full_name="Test Customer", email="customer@example.test"),
            Customer(id=2, full_name="Other Customer", email="other@example.test"),
        ])
        db.flush()
        db.add_all([
            Recipient(id=1, customer_id=1, full_name="Test Recipient", phone_number="+263770000001"),
            Recipient(id=2, customer_id=2, full_name="Other Recipient", phone_number="+263770000002"),
        ])
        db.commit()

    def override_get_db():
        with TestingSession() as db:
            yield db

    api = create_app()
    api.dependency_overrides[get_db] = override_get_db
    with TestClient(api) as test_client:
        yield test_client
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
