"""Tests for the external_reference_url field on Incident."""

from tests.factories import IncidentFactory


def test_incident_external_reference_url_default_none(session):
    """Tests that external_reference_url defaults to None."""
    incident = IncidentFactory()
    assert incident.external_reference_url is None


def test_incident_external_reference_url_set_on_create(session):
    """Tests that external_reference_url can be set during creation."""
    url = "https://external-tracker.example.com/issues/123"
    incident = IncidentFactory(external_reference_url=url)
    assert incident.external_reference_url == url


def test_incident_external_reference_url_update(session):
    """Tests that external_reference_url can be updated."""
    incident = IncidentFactory()
    assert incident.external_reference_url is None

    url = "https://external-tracker.example.com/issues/456"
    incident.external_reference_url = url
    session.flush()

    assert incident.external_reference_url == url


def test_incident_external_reference_url_nullable(session):
    """Tests that external_reference_url can be set back to None."""
    url = "https://external-tracker.example.com/issues/789"
    incident = IncidentFactory(external_reference_url=url)
    assert incident.external_reference_url == url

    incident.external_reference_url = None
    session.flush()

    assert incident.external_reference_url is None


def test_incident_create_schema_accepts_external_reference_url():
    """Tests that IncidentCreate schema accepts external_reference_url."""
    from dispatch.incident.models import IncidentCreate

    data = {
        "title": "Test Incident",
        "description": "A test incident",
        "external_reference_url": "https://example.com/ref/1",
    }
    schema = IncidentCreate(**data)
    assert schema.external_reference_url == "https://example.com/ref/1"


def test_incident_create_schema_external_reference_url_optional():
    """Tests that external_reference_url is optional in IncidentCreate."""
    from dispatch.incident.models import IncidentCreate

    data = {
        "title": "Test Incident",
        "description": "A test incident",
    }
    schema = IncidentCreate(**data)
    assert schema.external_reference_url is None


def test_incident_update_schema_accepts_external_reference_url():
    """Tests that IncidentUpdate schema accepts external_reference_url."""
    from dispatch.incident.models import IncidentUpdate

    data = {
        "title": "Test Incident",
        "description": "A test incident",
        "incident_priority": {"name": "High", "project": {"name": "Test"}},
        "incident_severity": {"name": "High", "project": {"name": "Test"}},
        "incident_type": {"name": "Test", "project": {"name": "Test"}},
        "external_reference_url": "https://example.com/ref/2",
    }
    schema = IncidentUpdate(**data)
    assert schema.external_reference_url == "https://example.com/ref/2"


def test_incident_read_schema_includes_external_reference_url():
    """Tests that IncidentRead schema includes external_reference_url."""
    from dispatch.incident.models import IncidentRead

    fields = IncidentRead.model_fields
    assert "external_reference_url" in fields


def test_incident_read_minimal_schema_includes_external_reference_url():
    """Tests that IncidentReadMinimal schema includes external_reference_url."""
    from dispatch.incident.models import IncidentReadMinimal

    fields = IncidentReadMinimal.model_fields
    assert "external_reference_url" in fields
