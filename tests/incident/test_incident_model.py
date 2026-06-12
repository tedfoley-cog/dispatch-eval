from dispatch.incident.models import (
    IncidentCreate,
    IncidentRead,
    IncidentReadMinimal,
    IncidentUpdate,
)
from tests.factories import IncidentFactory


def test_incident_model_external_reference_url_default(session):
    """The column defaults to None when not provided."""
    incident = IncidentFactory()
    assert incident.external_reference_url is None


def test_incident_model_external_reference_url_set(session):
    """The column stores a URL string."""
    url = "https://jira.example.com/browse/INC-42"
    incident = IncidentFactory(external_reference_url=url)
    session.flush()
    session.refresh(incident)
    assert incident.external_reference_url == url


def test_incident_create_schema_without_url():
    """IncidentCreate accepts missing external_reference_url."""
    data = IncidentCreate(
        title="Test",
        description="desc",
    )
    assert data.external_reference_url is None


def test_incident_create_schema_with_url():
    """IncidentCreate accepts an external_reference_url."""
    url = "https://example.com/ref"
    data = IncidentCreate(
        title="Test",
        description="desc",
        external_reference_url=url,
    )
    assert data.external_reference_url == url


def test_incident_update_schema_includes_url():
    """IncidentUpdate carries external_reference_url through dict()."""
    url = "https://example.com/ref"
    data = IncidentUpdate(
        title="Test",
        description="desc",
        incident_priority={"name": "low", "project": {"name": "default"}},
        incident_severity={"name": "low", "project": {"name": "default"}},
        incident_type={"name": "low", "project": {"name": "default"}},
        external_reference_url=url,
    )
    d = data.dict(exclude_unset=True)
    assert d["external_reference_url"] == url


def test_incident_update_schema_url_excluded_when_unset():
    """external_reference_url is excluded from dict when not provided."""
    data = IncidentUpdate(
        title="Test",
        description="desc",
        incident_priority={"name": "low", "project": {"name": "default"}},
        incident_severity={"name": "low", "project": {"name": "default"}},
        incident_type={"name": "low", "project": {"name": "default"}},
    )
    d = data.dict(exclude_unset=True)
    assert "external_reference_url" not in d


def test_incident_read_schema_includes_url(session):
    """IncidentRead serialises external_reference_url."""
    url = "https://example.com/ref"
    incident = IncidentFactory(external_reference_url=url)
    read = IncidentRead.from_orm(incident)
    assert read.external_reference_url == url


def test_incident_read_minimal_schema_includes_url(session):
    """IncidentReadMinimal serialises external_reference_url."""
    url = "https://example.com/ref"
    incident = IncidentFactory(external_reference_url=url)
    read = IncidentReadMinimal.from_orm(incident)
    assert read.external_reference_url == url
