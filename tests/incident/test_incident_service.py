"""Tests for the incident service with external_reference_url field."""

from tests.factories import IncidentFactory


def test_incident_create_with_external_reference_url(session):
    """Test that an incident can be created with an external_reference_url."""
    url = "https://jira.example.com/browse/INC-123"
    incident = IncidentFactory(external_reference_url=url)
    assert incident.external_reference_url == url


def test_incident_create_without_external_reference_url(session):
    """Test that an incident can be created without external_reference_url (defaults to None)."""
    incident = IncidentFactory()
    assert incident.external_reference_url is None


def test_incident_update_external_reference_url(session):
    """Test that external_reference_url can be updated on an existing incident."""
    incident = IncidentFactory()
    assert incident.external_reference_url is None

    incident.external_reference_url = "https://pagerduty.example.com/incidents/ABC"
    session.add(incident)
    session.commit()

    assert incident.external_reference_url == "https://pagerduty.example.com/incidents/ABC"


def test_incident_pydantic_read_model_includes_external_reference_url(session):
    """Test that the IncidentRead Pydantic model exposes external_reference_url."""
    from dispatch.incident.models import IncidentRead

    assert "external_reference_url" in IncidentRead.model_fields


def test_incident_pydantic_create_model_includes_external_reference_url(session):
    """Test that the IncidentCreate Pydantic model includes external_reference_url."""
    from dispatch.incident.models import IncidentCreate

    assert "external_reference_url" in IncidentCreate.model_fields


def test_incident_pydantic_update_model_includes_external_reference_url(session):
    """Test that the IncidentUpdate Pydantic model includes external_reference_url."""
    from dispatch.incident.models import IncidentUpdate

    assert "external_reference_url" in IncidentUpdate.model_fields


def test_incident_pydantic_read_minimal_model_includes_external_reference_url(session):
    """Test that the IncidentReadMinimal Pydantic model includes external_reference_url."""
    from dispatch.incident.models import IncidentReadMinimal

    assert "external_reference_url" in IncidentReadMinimal.model_fields
