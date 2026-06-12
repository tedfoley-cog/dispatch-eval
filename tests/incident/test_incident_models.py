"""Tests for the external_reference_url field on the Incident model and schemas."""

from dispatch.incident.models import (
    Incident,
    IncidentCreate,
    IncidentRead,
    IncidentReadMinimal,
    IncidentUpdate,
)


def test_incident_model_external_reference_url_default(session, incident):
    """The column defaults to None when not set."""
    assert incident.external_reference_url is None


def test_incident_model_external_reference_url_set(session, incident):
    """The column can be persisted and read back."""
    url = "https://external-tracker.example.com/INC-42"
    incident.external_reference_url = url
    session.add(incident)
    session.commit()

    refreshed = session.query(Incident).filter(Incident.id == incident.id).one()
    assert refreshed.external_reference_url == url


def test_incident_create_schema_without_field():
    """IncidentCreate accepts input without external_reference_url."""
    data = IncidentCreate(title="Test", description="desc")
    assert data.external_reference_url is None


def test_incident_create_schema_with_field():
    """IncidentCreate accepts external_reference_url."""
    url = "https://jira.example.com/browse/INC-1"
    data = IncidentCreate(title="Test", description="desc", external_reference_url=url)
    assert data.external_reference_url == url


def test_incident_update_schema_includes_field():
    """IncidentUpdate accepts external_reference_url."""
    url = "https://pagerduty.example.com/incidents/P123"
    data = IncidentUpdate(
        title="Test",
        description="desc",
        incident_priority={"name": "High", "project": {"name": "default"}},
        incident_severity={"name": "High", "project": {"name": "default"}},
        incident_type={"name": "Default", "project": {"name": "default"}},
        external_reference_url=url,
    )
    assert data.external_reference_url == url


def test_incident_read_schema_includes_field(incident):
    """IncidentRead exposes external_reference_url."""
    url = "https://ext.example.com/ref"
    incident.external_reference_url = url
    read = IncidentRead.from_orm(incident)
    assert read.external_reference_url == url


def test_incident_read_minimal_schema_includes_field(incident):
    """IncidentReadMinimal exposes external_reference_url."""
    url = "https://ext.example.com/ref-minimal"
    incident.external_reference_url = url
    read = IncidentReadMinimal.from_orm(incident)
    assert read.external_reference_url == url
