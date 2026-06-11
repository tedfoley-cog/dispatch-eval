from dispatch.incident.models import (
    Incident,
    IncidentCreate,
    IncidentRead,
    IncidentReadMinimal,
    IncidentUpdate,
)


def test_get(session, incident: Incident):
    from dispatch.incident.service import get

    t_incident = get(db_session=session, incident_id=incident.id)
    assert t_incident is not None
    assert t_incident.id == incident.id


def test_get_all(session, incident: Incident):
    from dispatch.incident.service import get_all

    t_incidents = list(get_all(db_session=session, project_id=incident.project.id))
    assert len(t_incidents) > 0


def test_external_reference_url_default_none(session, incident: Incident):
    """The field defaults to None when not explicitly set."""
    assert incident.external_reference_url is None


def test_external_reference_url_persists(session, incident: Incident):
    """Setting the column value round-trips through the DB."""
    url = "https://example.com/ext/12345"
    incident.external_reference_url = url
    session.add(incident)
    session.commit()

    from dispatch.incident.service import get

    refreshed = get(db_session=session, incident_id=incident.id)
    assert refreshed.external_reference_url == url


def test_incident_create_schema_accepts_external_reference_url():
    """IncidentCreate allows external_reference_url as an optional field."""
    data = IncidentCreate(
        title="Test",
        description="A test incident",
        external_reference_url="https://jira.example.com/browse/INC-1",
    )
    assert data.external_reference_url == "https://jira.example.com/browse/INC-1"


def test_incident_create_schema_defaults_to_none():
    """IncidentCreate defaults external_reference_url to None."""
    data = IncidentCreate(title="Test", description="A test incident")
    assert data.external_reference_url is None


def test_incident_update_schema_accepts_external_reference_url():
    """IncidentUpdate allows external_reference_url as an optional field."""
    from dispatch.incident.priority.models import IncidentPriorityBase
    from dispatch.incident.severity.models import IncidentSeverityBase
    from dispatch.incident.type.models import IncidentTypeBase

    data = IncidentUpdate(
        title="Updated",
        description="Updated description",
        incident_priority=IncidentPriorityBase(name="Low", project={"name": "default"}),
        incident_severity=IncidentSeverityBase(name="Low", project={"name": "default"}),
        incident_type=IncidentTypeBase(name="Other", project={"name": "default"}),
        external_reference_url="https://jira.example.com/browse/INC-2",
    )
    assert data.external_reference_url == "https://jira.example.com/browse/INC-2"


def test_incident_read_schema_includes_external_reference_url(session, incident: Incident):
    """IncidentRead exposes the field."""
    incident.external_reference_url = "https://ext.example.com/ref/99"
    session.add(incident)
    session.commit()
    session.refresh(incident)

    read_data = IncidentRead.from_orm(incident)
    assert read_data.external_reference_url == "https://ext.example.com/ref/99"


def test_incident_read_minimal_schema_includes_external_reference_url(session, incident: Incident):
    """IncidentReadMinimal exposes the field."""
    incident.external_reference_url = "https://ext.example.com/ref/100"
    session.add(incident)
    session.commit()
    session.refresh(incident)

    read_data = IncidentReadMinimal.from_orm(incident)
    assert read_data.external_reference_url == "https://ext.example.com/ref/100"
