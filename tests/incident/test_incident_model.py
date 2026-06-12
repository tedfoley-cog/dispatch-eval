"""Tests for the Incident model external_reference_url field."""

from dispatch.incident.models import (
    IncidentBase,
    IncidentCreate,
    IncidentRead,
    IncidentReadMinimal,
    IncidentUpdate,
)
from tests.factories import IncidentFactory


def test_incident_model_external_reference_url_default(session):
    """The SQLAlchemy model defaults external_reference_url to None."""
    incident = IncidentFactory()
    assert incident.external_reference_url is None


def test_incident_model_external_reference_url_set(session):
    """external_reference_url can be persisted via the ORM."""
    incident = IncidentFactory(external_reference_url="https://jira.example.com/TICKET-1")
    session.flush()
    session.refresh(incident)
    assert incident.external_reference_url == "https://jira.example.com/TICKET-1"


def test_incident_base_schema_default():
    """IncidentBase schema defaults external_reference_url to None."""
    data = IncidentBase(title="t", description="d")
    assert data.external_reference_url is None


def test_incident_base_schema_with_url():
    """IncidentBase schema accepts an external_reference_url."""
    data = IncidentBase(
        title="t",
        description="d",
        external_reference_url="https://example.com/ref",
    )
    assert data.external_reference_url == "https://example.com/ref"


def test_incident_read_contains_external_reference_url(session):
    """IncidentRead round-trips external_reference_url through from_orm."""
    incident = IncidentFactory(external_reference_url="https://ext.example.com/123")
    read_model = IncidentRead.from_orm(incident)
    assert read_model.external_reference_url == "https://ext.example.com/123"


def test_incident_read_minimal_contains_external_reference_url(session):
    """IncidentReadMinimal round-trips external_reference_url through from_orm."""
    incident = IncidentFactory(external_reference_url="https://ext.example.com/456")
    read_model = IncidentReadMinimal.from_orm(incident)
    assert read_model.external_reference_url == "https://ext.example.com/456"


def test_incident_update_schema_accepts_external_reference_url():
    """IncidentUpdate schema accepts external_reference_url."""
    data = {
        "title": "t",
        "description": "d",
        "incident_priority": {"name": "Low", "project": {"name": "default"}},
        "incident_severity": {"name": "Low", "project": {"name": "default"}},
        "incident_type": {"name": "Default", "project": {"name": "default"}},
        "external_reference_url": "https://example.com/ticket/42",
    }
    schema = IncidentUpdate(**data)
    assert schema.external_reference_url == "https://example.com/ticket/42"


def test_incident_create_schema_accepts_external_reference_url():
    """IncidentCreate schema accepts external_reference_url."""
    schema = IncidentCreate(
        title="t",
        description="d",
        external_reference_url="https://example.com/ref",
    )
    assert schema.external_reference_url == "https://example.com/ref"
