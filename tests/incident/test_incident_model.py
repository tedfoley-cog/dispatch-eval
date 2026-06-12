from dispatch.incident.models import (
    Incident,
    IncidentCreate,
    IncidentRead,
    IncidentReadMinimal,
    IncidentUpdate,
)


def test_incident_model_external_reference_url_default(session, incident):
    """The column defaults to None when not set."""
    assert incident.external_reference_url is None


def test_incident_model_external_reference_url_set(session, incident):
    """The column can be set to a URL string."""
    url = "https://jira.example.com/browse/INC-42"
    incident.external_reference_url = url
    session.add(incident)
    session.flush()

    refreshed = session.query(Incident).filter(Incident.id == incident.id).one()
    assert refreshed.external_reference_url == url


def test_incident_model_external_reference_url_nullable(session, incident):
    """The column can be explicitly set back to None."""
    incident.external_reference_url = "https://example.com"
    session.add(incident)
    session.flush()

    incident.external_reference_url = None
    session.add(incident)
    session.flush()

    refreshed = session.query(Incident).filter(Incident.id == incident.id).one()
    assert refreshed.external_reference_url is None


def test_incident_create_schema_accepts_external_reference_url():
    """IncidentCreate accepts external_reference_url."""
    data = IncidentCreate(
        title="Test",
        description="desc",
        external_reference_url="https://example.com/ref",
    )
    assert data.external_reference_url == "https://example.com/ref"


def test_incident_create_schema_defaults_to_none():
    """IncidentCreate defaults external_reference_url to None."""
    data = IncidentCreate(title="Test", description="desc")
    assert data.external_reference_url is None


def test_incident_update_schema_accepts_external_reference_url():
    """IncidentUpdate accepts external_reference_url."""
    data = IncidentUpdate(
        title="Test",
        description="desc",
        incident_priority={"name": "Low", "project": {"name": "default"}},
        incident_severity={"name": "Low", "project": {"name": "default"}},
        incident_type={"name": "Test", "project": {"name": "default"}},
        external_reference_url="https://example.com/ref",
    )
    assert data.external_reference_url == "https://example.com/ref"


def test_incident_update_schema_defaults_to_none():
    """IncidentUpdate defaults external_reference_url to None."""
    data = IncidentUpdate(
        title="Test",
        description="desc",
        incident_priority={"name": "Low", "project": {"name": "default"}},
        incident_severity={"name": "Low", "project": {"name": "default"}},
        incident_type={"name": "Test", "project": {"name": "default"}},
    )
    assert data.external_reference_url is None


def test_incident_read_schema_includes_external_reference_url(incident):
    """IncidentRead exposes external_reference_url."""
    incident.external_reference_url = "https://example.com/ref"
    data = IncidentRead.from_orm(incident)
    assert data.external_reference_url == "https://example.com/ref"


def test_incident_read_minimal_schema_includes_external_reference_url(incident):
    """IncidentReadMinimal exposes external_reference_url."""
    incident.external_reference_url = "https://example.com/ref"
    data = IncidentReadMinimal.from_orm(incident)
    assert data.external_reference_url == "https://example.com/ref"
