from dispatch.incident.models import (
    IncidentCreate,
    IncidentRead,
    IncidentReadMinimal,
    IncidentUpdate,
)
from tests.factories import IncidentFactory


def test_incident_factory_default_has_no_external_reference_url(session):
    """The factory creates incidents without external_reference_url by default."""
    incident = IncidentFactory()
    assert incident.external_reference_url is None


def test_incident_external_reference_url_set(session):
    """external_reference_url can be set on the SQLAlchemy model."""
    url = "https://jira.example.com/browse/INC-42"
    incident = IncidentFactory(external_reference_url=url)
    assert incident.external_reference_url == url


def test_incident_create_schema_without_url():
    """IncidentCreate accepts payloads without external_reference_url."""
    data = IncidentCreate(title="Test", description="desc")
    assert data.external_reference_url is None


def test_incident_create_schema_with_url():
    """IncidentCreate accepts an external_reference_url."""
    url = "https://jira.example.com/browse/INC-1"
    data = IncidentCreate(title="Test", description="desc", external_reference_url=url)
    assert data.external_reference_url == url


def test_incident_read_schema_includes_external_reference_url(session, incident):
    """IncidentRead exposes external_reference_url."""
    read = IncidentRead.from_orm(incident)
    assert read.external_reference_url is None


def test_incident_read_minimal_schema_includes_external_reference_url(session, incident):
    """IncidentReadMinimal exposes external_reference_url."""
    read = IncidentReadMinimal.from_orm(incident)
    assert read.external_reference_url is None


def test_incident_read_schema_with_url(session):
    """IncidentRead round-trips a non-null external_reference_url."""
    url = "https://example.com/ref"
    incident = IncidentFactory(external_reference_url=url)
    read = IncidentRead.from_orm(incident)
    assert read.external_reference_url == url


def test_incident_update_schema_with_url():
    """IncidentUpdate accepts external_reference_url."""
    url = "https://example.com/ref"
    data = {
        "title": "Updated",
        "description": "desc",
        "incident_priority": {"name": "High", "project": {"name": "default"}},
        "incident_severity": {"name": "High", "project": {"name": "default"}},
        "incident_type": {"name": "Test", "project": {"name": "default"}},
        "external_reference_url": url,
    }
    update = IncidentUpdate(**data)
    assert update.external_reference_url == url


def test_incident_update_schema_without_url():
    """IncidentUpdate defaults external_reference_url to None."""
    data = {
        "title": "Updated",
        "description": "desc",
        "incident_priority": {"name": "High", "project": {"name": "default"}},
        "incident_severity": {"name": "High", "project": {"name": "default"}},
        "incident_type": {"name": "Test", "project": {"name": "default"}},
    }
    update = IncidentUpdate(**data)
    assert update.external_reference_url is None
