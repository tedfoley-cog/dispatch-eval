from dispatch.incident.models import (
    IncidentCreate,
    IncidentRead,
    IncidentReadMinimal,
    IncidentUpdate,
)


def test_incident_create_schema_accepts_external_reference_url():
    """IncidentCreate accepts optional external_reference_url."""
    data = IncidentCreate(
        title="Test",
        description="desc",
        external_reference_url="https://jira.example.com/browse/INC-1",
    )
    assert data.external_reference_url == "https://jira.example.com/browse/INC-1"


def test_incident_create_schema_defaults_external_reference_url_to_none():
    """IncidentCreate defaults external_reference_url to None."""
    data = IncidentCreate(title="Test", description="desc")
    assert data.external_reference_url is None


def test_incident_factory_has_external_reference_url(session, incident):
    """Incident created via factory exposes external_reference_url (defaults to None)."""
    assert hasattr(incident, "external_reference_url")
    assert incident.external_reference_url is None


def test_incident_external_reference_url_persists(session, incident):
    """Setting external_reference_url on an Incident persists to DB."""
    incident.external_reference_url = "https://ext.example.com/ref/42"
    session.commit()
    session.refresh(incident)
    assert incident.external_reference_url == "https://ext.example.com/ref/42"


def test_incident_read_schema_includes_external_reference_url(session, incident):
    """IncidentRead serialises external_reference_url."""
    incident.external_reference_url = "https://ext.example.com/ref/99"
    session.commit()
    session.refresh(incident)
    read = IncidentRead.from_orm(incident)
    assert read.external_reference_url == "https://ext.example.com/ref/99"


def test_incident_read_minimal_schema_includes_external_reference_url(session, incident):
    """IncidentReadMinimal serialises external_reference_url."""
    incident.external_reference_url = "https://ext.example.com/ref/100"
    session.commit()
    session.refresh(incident)
    read = IncidentReadMinimal.from_orm(incident)
    assert read.external_reference_url == "https://ext.example.com/ref/100"


def test_incident_update_schema_accepts_external_reference_url():
    """IncidentUpdate accepts optional external_reference_url."""
    data = IncidentUpdate(
        title="Test",
        description="desc",
        incident_priority={"name": "Low"},
        incident_severity={"name": "Low"},
        incident_type={"name": "Default"},
        external_reference_url="https://jira.example.com/browse/INC-2",
    )
    assert data.external_reference_url == "https://jira.example.com/browse/INC-2"


def test_incident_update_propagates_external_reference_url(session, incident):
    """Updating an incident via service.update sets external_reference_url."""
    from dispatch.incident.service import update
    from dispatch.incident.models import IncidentUpdate as IncidentUpdateSchema

    update_data = IncidentUpdateSchema(
        title=incident.title,
        description=incident.description,
        incident_priority={"name": incident.incident_priority.name},
        incident_severity={"name": incident.incident_severity.name},
        incident_type={"name": incident.incident_type.name},
        external_reference_url="https://ext.example.com/updated",
    )
    updated = update(db_session=session, incident=incident, incident_in=update_data)
    assert updated.external_reference_url == "https://ext.example.com/updated"
