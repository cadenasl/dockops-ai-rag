import asyncio
from contextlib import nullcontext
from unittest.mock import AsyncMock

import pytest
from sqlalchemy.exc import SQLAlchemyError

from app.main import app, engine, lifespan


def test_liveness_returns_200(client, mock_db):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "up and running"}

    mock_db.execute.assert_not_awaited()


def test_readiness_returns_200(client, mock_db):
    response = client.get("/api/v1/get-ready-db")

    assert response.status_code == 200
    assert response.json() == {"status": "ready", "database": "connected"}
    mock_db.execute.assert_awaited_once()


def test_readiness_returns_503_on_database_error(client, mock_db):
    mock_db.execute.side_effect = SQLAlchemyError("Database error")

    response = client.get("/api/v1/get-ready-db")

    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}

    mock_db.execute.assert_awaited()

def test_readiness_returns_503_on_network_error(client, mock_db):
    mock_db.execute.side_effect = OSError("Network error")

    response = client.get("/api/v1/get-ready-db")

    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}

    mock_db.execute.assert_awaited()


def test_readiness_returns_503_on_timeout_error(client, mock_db):
    mock_db.execute.side_effect = TimeoutError("Timeout error")

    response = client.get("/api/v1/get-ready-db")

    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}

    mock_db.execute.assert_awaited()