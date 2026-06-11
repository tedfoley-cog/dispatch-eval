import pytest

from dispatch.incident.models import (
    IncidentBase,
    IncidentCreate,
)


def test_incident_has_external_reference_url(session, incident):
    """The SQLAlchemy model exposes the column and defaults to None."""
    assert hasattr(incident, "external_reference_url")
    assert incident.external_reference_url is None


def test_incident_external_reference_url_persists(session, incident):
    """The column value round-trips through the ORM."""
    url = "https://jira.example.com/browse/INC-42"
    incident.external_reference_url = url
    session.flush()
    session.refresh(incident)
    assert incident.external_reference_url == url


def test_incident_base_schema_default():
    """IncidentBase accepts external_reference_url and defaults to None."""
    data = IncidentBase(title="Test", description="desc")
    assert data.external_reference_url is None


def test_incident_base_schema_with_url():
    """IncidentBase can be constructed with an explicit URL."""
    url = "https://example.com/ref"
    data = IncidentBase(title="Test", description="desc", external_reference_url=url)
    assert data.external_reference_url == url


def test_incident_create_schema_accepts_url():
    """IncidentCreate inherits the field from IncidentBase."""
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


@pytest.mark.parametrize(
    "url",
    [
        None,
        "https://jira.example.com/browse/INC-1",
        "https://pagerduty.example.com/incidents/P123",
    ],
)
def test_incident_base_schema_various_urls(url):
    """IncidentBase handles None and various URL strings."""
    data = IncidentBase(title="Test", description="desc", external_reference_url=url)
    assert data.external_reference_url == url
