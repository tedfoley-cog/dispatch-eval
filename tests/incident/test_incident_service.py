from dispatch.incident.models import (
    Incident,
    IncidentCreate,
    IncidentUpdate,
    IncidentRead,
    IncidentReadMinimal,
)


def test_incident_model_has_external_reference_url(session, incident):
    """The SQLAlchemy model exposes the column and defaults to None."""
    assert hasattr(incident, "external_reference_url")
    assert incident.external_reference_url is None


def test_incident_create_with_external_reference_url(session, incident):
    """The field can be set directly on the ORM object and persisted."""
    url = "https://jira.example.com/browse/INC-42"
    incident.external_reference_url = url
    session.commit()

    refreshed = session.query(Incident).filter(Incident.id == incident.id).first()
    assert refreshed.external_reference_url == url


def test_incident_update_external_reference_url(session, incident):
    """The field can be updated after creation."""
    incident.external_reference_url = "https://example.com/old"
    session.commit()

    incident.external_reference_url = "https://example.com/new"
    session.commit()

    refreshed = session.query(Incident).filter(Incident.id == incident.id).first()
    assert refreshed.external_reference_url == "https://example.com/new"


def test_incident_clear_external_reference_url(session, incident):
    """The field can be cleared back to None."""
    incident.external_reference_url = "https://example.com/temp"
    session.commit()

    incident.external_reference_url = None
    session.commit()

    refreshed = session.query(Incident).filter(Incident.id == incident.id).first()
    assert refreshed.external_reference_url is None


def test_incident_create_schema_accepts_external_reference_url():
    """IncidentCreate Pydantic model accepts external_reference_url."""
    data = IncidentCreate(
        title="Test",
        description="Test incident",
        external_reference_url="https://example.com/ref",
    )
    assert data.external_reference_url == "https://example.com/ref"


def test_incident_create_schema_defaults_to_none():
    """IncidentCreate defaults external_reference_url to None."""
    data = IncidentCreate(title="Test", description="Test incident")
    assert data.external_reference_url is None


def test_incident_update_schema_accepts_external_reference_url():
    """IncidentUpdate Pydantic model accepts external_reference_url."""
    data = IncidentUpdate(
        title="Test",
        description="Test incident",
        incident_priority={"name": "High", "project": {"name": "default"}},
        incident_severity={"name": "High", "project": {"name": "default"}},
        incident_type={"name": "Default", "project": {"name": "default"}},
        external_reference_url="https://example.com/ref",
    )
    assert data.external_reference_url == "https://example.com/ref"


def test_incident_read_schema_includes_external_reference_url(session, incident):
    """IncidentRead schema exposes external_reference_url."""
    assert "external_reference_url" in IncidentRead.model_fields


def test_incident_read_minimal_schema_includes_external_reference_url():
    """IncidentReadMinimal schema exposes external_reference_url."""
    assert "external_reference_url" in IncidentReadMinimal.model_fields
