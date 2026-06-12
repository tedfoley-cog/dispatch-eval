"""Tests for the external_reference_url field on the Incident model."""

from dispatch.incident.models import (
    IncidentCreate,
    IncidentRead,
    IncidentReadMinimal,
    IncidentUpdate,
)


def test_incident_factory_default_no_external_reference_url(session, incident):
    """The factory-created incident should have no external_reference_url by default."""
    assert incident.external_reference_url is None


def test_incident_model_stores_external_reference_url(session, incident):
    """Setting external_reference_url on the model should persist."""
    incident.external_reference_url = "https://external.example.com/ref/123"
    session.add(incident)
    session.flush()

    from dispatch.incident.service import get

    fetched = get(db_session=session, incident_id=incident.id)
    assert fetched.external_reference_url == "https://external.example.com/ref/123"


def test_incident_create_schema_accepts_external_reference_url():
    """IncidentCreate should accept and expose external_reference_url."""
    data = IncidentCreate(
        title="Test",
        description="desc",
        external_reference_url="https://jira.example.com/browse/INC-1",
    )
    assert data.external_reference_url == "https://jira.example.com/browse/INC-1"


def test_incident_create_schema_defaults_to_none():
    """IncidentCreate should default external_reference_url to None."""
    data = IncidentCreate(title="Test", description="desc")
    assert data.external_reference_url is None


def test_incident_read_schema_includes_external_reference_url(session, incident):
    """IncidentRead should serialize external_reference_url."""
    incident.external_reference_url = "https://example.com/ext"
    schema = IncidentRead.from_orm(incident)
    assert schema.external_reference_url == "https://example.com/ext"


def test_incident_read_minimal_schema_includes_external_reference_url(session, incident):
    """IncidentReadMinimal should serialize external_reference_url."""
    incident.external_reference_url = "https://example.com/ext-min"
    schema = IncidentReadMinimal.from_orm(incident)
    assert schema.external_reference_url == "https://example.com/ext-min"


def _build_incident_update(**overrides):
    """Helper to build a valid IncidentUpdate with minimal required fields."""
    from dispatch.incident.priority.models import IncidentPriorityBase
    from dispatch.incident.severity.models import IncidentSeverityBase
    from dispatch.incident.type.models import IncidentTypeBase

    defaults = {
        "title": "Test Title",
        "description": "Test Description",
        "incident_priority": IncidentPriorityBase(
            name="Low", project={"name": "project"}, default=False, page_commander=False
        ),
        "incident_severity": IncidentSeverityBase(
            name="Low", project={"name": "project"}, default=False
        ),
        "incident_type": IncidentTypeBase(name="Test", project={"name": "project"}, default=False),
    }
    defaults.update(overrides)
    return IncidentUpdate(**defaults)


def test_incident_update_schema_accepts_external_reference_url():
    """IncidentUpdate should accept external_reference_url."""
    data = _build_incident_update(
        external_reference_url="https://external.example.com/update",
    )
    assert data.external_reference_url == "https://external.example.com/update"


def test_incident_update_schema_external_reference_url_defaults_none():
    """IncidentUpdate external_reference_url should default to None."""
    data = _build_incident_update()
    assert data.external_reference_url is None
