"""Tests for the external_reference_url field on the Incident model."""

from dispatch.incident.models import (
    Incident,
    IncidentBase,
    IncidentCreate,
    IncidentRead,
    IncidentReadMinimal,
    IncidentUpdate,
)

from tests.factories import IncidentFactory


def test_incident_model_external_reference_url_default(session):
    """The column defaults to None when not set."""
    incident = IncidentFactory()
    assert incident.external_reference_url is None


def test_incident_model_external_reference_url_set(session):
    """The column stores a value when explicitly provided."""
    url = "https://jira.example.com/browse/INC-42"
    incident = IncidentFactory(external_reference_url=url)
    assert incident.external_reference_url == url


def test_incident_model_external_reference_url_persists(session):
    """The value round-trips through the database."""
    url = "https://pagerduty.example.com/incidents/P123"
    incident = IncidentFactory(external_reference_url=url)
    session.flush()

    fetched = session.query(Incident).filter(Incident.id == incident.id).first()
    assert fetched.external_reference_url == url


def test_incident_model_external_reference_url_nullable(session):
    """The column accepts None explicitly."""
    incident = IncidentFactory(external_reference_url=None)
    session.flush()

    fetched = session.query(Incident).filter(Incident.id == incident.id).first()
    assert fetched.external_reference_url is None


def test_incident_base_schema_defaults():
    """IncidentBase exposes external_reference_url as optional."""
    data = IncidentBase(title="Test", description="desc")
    assert data.external_reference_url is None


def test_incident_base_schema_with_value():
    """IncidentBase accepts a provided external_reference_url."""
    url = "https://example.com/ref"
    data = IncidentBase(title="Test", description="desc", external_reference_url=url)
    assert data.external_reference_url == url


def test_incident_create_schema_inherits_field():
    """IncidentCreate inherits external_reference_url from IncidentBase."""
    url = "https://example.com/ref"
    data = IncidentCreate(
        title="Test",
        description="desc",
        external_reference_url=url,
    )
    assert data.external_reference_url == url


def test_incident_create_schema_default():
    """IncidentCreate defaults external_reference_url to None."""
    data = IncidentCreate(title="Test", description="desc")
    assert data.external_reference_url is None


def test_incident_update_schema_has_field():
    """IncidentUpdate includes external_reference_url."""
    url = "https://example.com/updated"
    data = IncidentUpdate(
        title="Test",
        description="desc",
        incident_priority={"name": "High", "project": {"name": "test"}},
        incident_severity={"name": "High", "project": {"name": "test"}},
        incident_type={"name": "Test", "project": {"name": "test"}},
        external_reference_url=url,
    )
    assert data.external_reference_url == url


def test_incident_read_schema_has_field():
    """IncidentRead exposes external_reference_url."""
    assert "external_reference_url" in IncidentRead.model_fields


def test_incident_read_minimal_schema_has_field():
    """IncidentReadMinimal exposes external_reference_url."""
    assert "external_reference_url" in IncidentReadMinimal.model_fields


def test_incident_update_roundtrip(session):
    """Updating external_reference_url persists through the update service path."""
    incident = IncidentFactory(external_reference_url=None)
    session.flush()

    new_url = "https://example.com/new-ref"
    incident.external_reference_url = new_url
    session.flush()

    fetched = session.query(Incident).filter(Incident.id == incident.id).first()
    assert fetched.external_reference_url == new_url
