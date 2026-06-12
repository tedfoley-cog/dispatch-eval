"""Tests for the Incident model external_reference_url field."""

from tests.factories import IncidentFactory


def test_incident_external_reference_url_default_none(session):
    """The external_reference_url column defaults to None."""
    incident = IncidentFactory()
    assert incident.external_reference_url is None


def test_incident_external_reference_url_set_on_create(session):
    """The external_reference_url column can be set at creation time."""
    url = "https://jira.example.com/browse/INC-42"
    incident = IncidentFactory(external_reference_url=url)
    assert incident.external_reference_url == url


def test_incident_external_reference_url_update(session):
    """The external_reference_url column can be updated after creation."""
    incident = IncidentFactory()
    assert incident.external_reference_url is None

    incident.external_reference_url = "https://pagerduty.example.com/incidents/P123"
    session.flush()

    refreshed = session.get(type(incident), incident.id)
    assert refreshed.external_reference_url == "https://pagerduty.example.com/incidents/P123"
