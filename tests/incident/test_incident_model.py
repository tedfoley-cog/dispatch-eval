from dispatch.incident.models import (
    IncidentBase,
    IncidentCreate,
    IncidentRead,
    IncidentReadMinimal,
    IncidentUpdate,
)


def test_incident_factory_default_external_reference_url(session, incident):
    """The factory-created incident should have external_reference_url default to None."""
    assert incident.external_reference_url is None


def test_incident_set_external_reference_url(session, incident):
    """Setting external_reference_url on the model should persist."""
    incident.external_reference_url = "https://example.com/ext/123"
    session.add(incident)
    session.flush()
    session.refresh(incident)
    assert incident.external_reference_url == "https://example.com/ext/123"


def test_incident_base_schema_includes_external_reference_url():
    """IncidentBase schema should accept external_reference_url."""
    schema = IncidentBase(
        title="test",
        description="test desc",
        external_reference_url="https://example.com/ref",
    )
    assert schema.external_reference_url == "https://example.com/ref"


def test_incident_base_schema_external_reference_url_optional():
    """external_reference_url should default to None when omitted."""
    schema = IncidentBase(title="test", description="test desc")
    assert schema.external_reference_url is None


def test_incident_create_schema_includes_external_reference_url():
    """IncidentCreate schema should accept external_reference_url."""
    schema = IncidentCreate(
        title="test",
        description="test desc",
        external_reference_url="https://jira.example.com/ISSUE-1",
    )
    assert schema.external_reference_url == "https://jira.example.com/ISSUE-1"


def test_incident_update_schema_includes_external_reference_url(
    session, incident_type, incident_priority, incident_severity
):
    """IncidentUpdate schema should accept external_reference_url."""
    schema = IncidentUpdate(
        title="test",
        description="test desc",
        incident_type={"name": incident_type.name},
        incident_priority={"name": incident_priority.name},
        incident_severity={"name": incident_severity.name},
        external_reference_url="https://ext.example.com/ref/456",
    )
    assert schema.external_reference_url == "https://ext.example.com/ref/456"


def test_incident_read_schema_includes_external_reference_url(session, incident):
    """IncidentRead schema should serialize external_reference_url."""
    incident.external_reference_url = "https://example.com/read-ref"
    session.add(incident)
    session.flush()
    session.refresh(incident)

    read = IncidentRead.from_orm(incident)
    assert read.external_reference_url == "https://example.com/read-ref"


def test_incident_read_minimal_schema_includes_external_reference_url(session, incident):
    """IncidentReadMinimal schema should serialize external_reference_url."""
    incident.external_reference_url = "https://example.com/min-ref"
    session.add(incident)
    session.flush()
    session.refresh(incident)

    read = IncidentReadMinimal.from_orm(incident)
    assert read.external_reference_url == "https://example.com/min-ref"
