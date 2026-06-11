"""Tests for the external_reference_url field on the Incident model."""

from dispatch.incident.models import (
    IncidentCreate,
    IncidentRead,
    IncidentReadMinimal,
    IncidentUpdate,
)

from tests.factories import IncidentFactory


def test_incident_model_external_reference_url_default_none(session):
    """The field defaults to None when not supplied."""
    incident = IncidentFactory()
    assert incident.external_reference_url is None


def test_incident_model_external_reference_url_persisted(session):
    """The field is persisted when set at creation time."""
    url = "https://jira.example.com/browse/INC-42"
    incident = IncidentFactory(external_reference_url=url)
    session.flush()
    session.refresh(incident)
    assert incident.external_reference_url == url


def test_incident_model_external_reference_url_update(session):
    """The field can be updated after creation."""
    incident = IncidentFactory()
    session.flush()
    assert incident.external_reference_url is None

    new_url = "https://pagerduty.example.com/incidents/P123"
    incident.external_reference_url = new_url
    session.commit()
    session.refresh(incident)
    assert incident.external_reference_url == new_url


def test_incident_model_external_reference_url_nullable(session):
    """The field can be set back to None."""
    url = "https://jira.example.com/browse/INC-99"
    incident = IncidentFactory(external_reference_url=url)
    session.flush()
    assert incident.external_reference_url == url

    incident.external_reference_url = None
    session.commit()
    session.refresh(incident)
    assert incident.external_reference_url is None


class TestPydanticSchemas:
    """Verify the field is present on Create / Update / Read Pydantic schemas."""

    def test_incident_create_schema_accepts_external_reference_url(self):
        data = IncidentCreate(
            title="Test",
            description="Test desc",
            external_reference_url="https://example.com/ref",
        )
        assert data.external_reference_url == "https://example.com/ref"

    def test_incident_create_schema_defaults_to_none(self):
        data = IncidentCreate(title="Test", description="Test desc")
        assert data.external_reference_url is None

    def test_incident_update_schema_accepts_external_reference_url(self):
        data = IncidentUpdate(
            title="Test",
            description="Test desc",
            incident_priority={"name": "Low", "project": {"name": "default"}},
            incident_severity={"name": "Low", "project": {"name": "default"}},
            incident_type={"name": "Default", "project": {"name": "default"}},
            external_reference_url="https://example.com/ref",
        )
        assert data.external_reference_url == "https://example.com/ref"

    def test_incident_update_schema_defaults_to_none(self):
        data = IncidentUpdate(
            title="Test",
            description="Test desc",
            incident_priority={"name": "Low", "project": {"name": "default"}},
            incident_severity={"name": "Low", "project": {"name": "default"}},
            incident_type={"name": "Default", "project": {"name": "default"}},
        )
        assert data.external_reference_url is None

    def test_incident_read_schema_includes_external_reference_url(self):
        assert "external_reference_url" in IncidentRead.model_fields

    def test_incident_read_minimal_schema_includes_external_reference_url(self):
        assert "external_reference_url" in IncidentReadMinimal.model_fields
