"""Tests for the Incident Pydantic schemas with external_reference_url."""

from dispatch.incident.models import IncidentBase, IncidentCreate, IncidentUpdate


def test_incident_base_external_reference_url_optional():
    """external_reference_url is optional and defaults to None."""
    schema = IncidentBase(title="Test", description="desc")
    assert schema.external_reference_url is None


def test_incident_base_external_reference_url_provided():
    """external_reference_url can be set to a string."""
    url = "https://jira.example.com/browse/INC-1"
    schema = IncidentBase(title="Test", description="desc", external_reference_url=url)
    assert schema.external_reference_url == url


def test_incident_create_inherits_external_reference_url():
    """IncidentCreate inherits external_reference_url from IncidentBase."""
    url = "https://jira.example.com/browse/INC-2"
    schema = IncidentCreate(title="Test", description="desc", external_reference_url=url)
    assert schema.external_reference_url == url


def test_incident_create_external_reference_url_default():
    """IncidentCreate defaults external_reference_url to None."""
    schema = IncidentCreate(title="Test", description="desc")
    assert schema.external_reference_url is None


def test_incident_update_external_reference_url():
    """IncidentUpdate supports external_reference_url."""
    url = "https://pagerduty.example.com/incidents/P456"
    schema = IncidentUpdate(
        title="Test",
        description="desc",
        incident_priority={"name": "High", "project": {"name": "Default"}},
        incident_severity={"name": "High", "project": {"name": "Default"}},
        incident_type={"name": "Type", "project": {"name": "Default"}},
        external_reference_url=url,
    )
    assert schema.external_reference_url == url


def test_incident_update_excludes_external_reference_url_when_unset():
    """external_reference_url is excluded from dict when not set."""
    schema = IncidentUpdate(
        title="Test",
        description="desc",
        incident_priority={"name": "High", "project": {"name": "Default"}},
        incident_severity={"name": "High", "project": {"name": "Default"}},
        incident_type={"name": "Type", "project": {"name": "Default"}},
    )
    data = schema.dict(exclude_unset=True)
    assert "external_reference_url" not in data
