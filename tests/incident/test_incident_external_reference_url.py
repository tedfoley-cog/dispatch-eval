"""Tests for the external_reference_url field on the Incident model."""

from dispatch.incident.models import (
    Incident,
    IncidentBase,
    IncidentCreate,
    IncidentRead,
    IncidentReadMinimal,
    IncidentUpdate,
)


def test_incident_model_external_reference_url_default(session, incident):
    """The field defaults to None on the SQLAlchemy model."""
    assert incident.external_reference_url is None


def test_incident_model_external_reference_url_set(session, incident):
    """The field can be persisted and read back."""
    url = "https://jira.example.com/browse/INC-42"
    incident.external_reference_url = url
    session.add(incident)
    session.flush()

    refreshed = session.query(Incident).filter(Incident.id == incident.id).first()
    assert refreshed.external_reference_url == url


def test_incident_base_schema_defaults_to_none():
    """IncidentBase accepts external_reference_url and defaults to None."""
    data = IncidentBase(title="t", description="d")
    assert data.external_reference_url is None


def test_incident_base_schema_accepts_url():
    """IncidentBase stores the provided URL."""
    url = "https://example.com/ref"
    data = IncidentBase(title="t", description="d", external_reference_url=url)
    assert data.external_reference_url == url


def test_incident_create_schema_includes_field():
    """IncidentCreate inherits external_reference_url from IncidentBase."""
    url = "https://example.com/ref"
    data = IncidentCreate(title="t", description="d", external_reference_url=url)
    assert data.external_reference_url == url


def test_incident_create_schema_defaults_to_none():
    """IncidentCreate defaults external_reference_url to None."""
    data = IncidentCreate(title="t", description="d")
    assert data.external_reference_url is None


def test_incident_update_schema_includes_field():
    """IncidentUpdate inherits external_reference_url from IncidentBase."""
    url = "https://example.com/update-ref"
    data = IncidentUpdate(
        title="t",
        description="d",
        incident_priority={"name": "Low", "project": {"name": "default"}},
        incident_severity={"name": "Low", "project": {"name": "default"}},
        incident_type={"name": "Default", "project": {"name": "default"}},
        external_reference_url=url,
    )
    assert data.external_reference_url == url


def test_incident_read_schema_includes_field():
    """IncidentRead exposes external_reference_url."""
    assert "external_reference_url" in IncidentRead.model_fields


def test_incident_read_minimal_schema_includes_field():
    """IncidentReadMinimal inherits external_reference_url from IncidentBase."""
    assert "external_reference_url" in IncidentReadMinimal.model_fields


def test_incident_model_external_reference_url_nullable(session, incident):
    """The field can be explicitly set to None."""
    incident.external_reference_url = "https://example.com"
    session.add(incident)
    session.flush()

    incident.external_reference_url = None
    session.add(incident)
    session.flush()

    refreshed = session.query(Incident).filter(Incident.id == incident.id).first()
    assert refreshed.external_reference_url is None


def test_incident_serialization_roundtrip(session, incident):
    """The field survives a model -> Pydantic -> dict roundtrip."""
    url = "https://pagerduty.example.com/incidents/P123"
    incident.external_reference_url = url
    session.add(incident)
    session.flush()

    read_model = IncidentBase(
        title=incident.title,
        description=incident.description,
        external_reference_url=incident.external_reference_url,
    )
    data = read_model.model_dump()
    assert data["external_reference_url"] == url
