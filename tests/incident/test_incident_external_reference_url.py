import pytest

from tests.factories import IncidentFactory

from dispatch.incident.models import (
    Incident,
    IncidentBase,
    IncidentCreate,
)


def test_incident_model_default_none(session):
    """The external_reference_url column defaults to None."""
    incident = IncidentFactory()
    assert incident.external_reference_url is None


def test_incident_model_stores_url(session):
    """The external_reference_url column persists a URL string."""
    url = "https://jira.example.com/browse/INC-42"
    incident = IncidentFactory(external_reference_url=url)
    session.flush()

    loaded = session.query(Incident).filter(Incident.id == incident.id).one()
    assert loaded.external_reference_url == url


def test_incident_model_update_url(session):
    """The external_reference_url column can be updated."""
    incident = IncidentFactory()
    session.flush()

    incident.external_reference_url = "https://example.com/updated"
    session.flush()

    loaded = session.query(Incident).filter(Incident.id == incident.id).one()
    assert loaded.external_reference_url == "https://example.com/updated"


def test_incident_model_clear_url(session):
    """The external_reference_url column can be cleared back to None."""
    incident = IncidentFactory(external_reference_url="https://example.com")
    session.flush()

    incident.external_reference_url = None
    session.flush()

    loaded = session.query(Incident).filter(Incident.id == incident.id).one()
    assert loaded.external_reference_url is None


def test_incident_base_schema_default():
    """IncidentBase schema defaults external_reference_url to None."""
    data = IncidentBase(title="t", description="d")
    assert data.external_reference_url is None


def test_incident_base_schema_with_url():
    """IncidentBase schema accepts an external_reference_url."""
    url = "https://example.com/ref"
    data = IncidentBase(title="t", description="d", external_reference_url=url)
    assert data.external_reference_url == url


def test_incident_create_schema_includes_field():
    """IncidentCreate inherits external_reference_url from IncidentBase."""
    url = "https://example.com/ref"
    data = IncidentCreate(title="t", description="d", external_reference_url=url)
    assert data.external_reference_url == url


def test_incident_create_schema_default():
    """IncidentCreate defaults external_reference_url to None."""
    data = IncidentCreate(title="t", description="d")
    assert data.external_reference_url is None


@pytest.mark.parametrize(
    "url",
    [
        None,
        "https://jira.example.com/browse/INC-1",
        "https://pagerduty.com/incidents/P12345",
        "",
    ],
)
def test_incident_base_schema_various_values(url):
    """IncidentBase schema accepts various external_reference_url values."""
    data = IncidentBase(title="t", description="d", external_reference_url=url)
    assert data.external_reference_url == url
