"""Tests for incident service covering the external_reference_url field."""

from tests.factories import IncidentFactory


def test_incident_external_reference_url_default_none(session):
    """Tests that external_reference_url defaults to None."""
    incident = IncidentFactory()
    assert incident.external_reference_url is None


def test_incident_external_reference_url_set_on_create(session):
    """Tests that external_reference_url can be set during creation."""
    url = "https://jira.example.com/browse/INC-123"
    incident = IncidentFactory(external_reference_url=url)
    assert incident.external_reference_url == url


def test_incident_external_reference_url_update(session):
    """Tests that external_reference_url can be updated."""
    incident = IncidentFactory()
    assert incident.external_reference_url is None

    url = "https://jira.example.com/browse/INC-456"
    incident.external_reference_url = url
    session.flush()

    from dispatch.incident.service import get

    refreshed = get(db_session=session, incident_id=incident.id)
    assert refreshed.external_reference_url == url


def test_incident_external_reference_url_pydantic_read(session):
    """Tests that external_reference_url is exposed in the IncidentRead schema."""
    from dispatch.incident.models import IncidentRead

    url = "https://jira.example.com/browse/INC-789"
    incident = IncidentFactory(external_reference_url=url)

    schema = IncidentRead.from_orm(incident)
    assert schema.external_reference_url == url


def test_incident_external_reference_url_pydantic_read_minimal(session):
    """Tests that external_reference_url is exposed in the IncidentReadMinimal schema."""
    from dispatch.incident.models import IncidentReadMinimal

    url = "https://example.com/ref/100"
    incident = IncidentFactory(external_reference_url=url)

    schema = IncidentReadMinimal.from_orm(incident)
    assert schema.external_reference_url == url


def test_incident_external_reference_url_pydantic_read_none(session):
    """Tests that external_reference_url defaults to None in Pydantic schemas."""
    from dispatch.incident.models import IncidentRead

    incident = IncidentFactory()
    schema = IncidentRead.from_orm(incident)
    assert schema.external_reference_url is None
