from dispatch.incident.models import (
    IncidentBase,
    IncidentCreate,
    IncidentUpdate,
)


def test_incident_model_has_external_reference_url(session, incident):
    """The SQLAlchemy Incident model stores and returns the field."""
    assert hasattr(incident, "external_reference_url")
    assert incident.external_reference_url is None

    incident.external_reference_url = "https://external.example.com/ref/123"
    session.flush()
    session.refresh(incident)
    assert incident.external_reference_url == "https://external.example.com/ref/123"


def test_incident_base_schema_accepts_external_reference_url():
    """IncidentBase accepts the optional external_reference_url field."""
    schema = IncidentBase(
        title="Test",
        description="Desc",
        external_reference_url="https://example.com",
    )
    assert schema.external_reference_url == "https://example.com"


def test_incident_base_schema_defaults_to_none():
    """IncidentBase defaults external_reference_url to None when omitted."""
    schema = IncidentBase(title="Test", description="Desc")
    assert schema.external_reference_url is None


def test_incident_create_schema_includes_external_reference_url():
    """IncidentCreate inherits the field from IncidentBase."""
    schema = IncidentCreate(
        title="Test",
        description="Desc",
        external_reference_url="https://jira.example.com/TICKET-1",
    )
    assert schema.external_reference_url == "https://jira.example.com/TICKET-1"


def test_incident_update_schema_includes_external_reference_url():
    """IncidentUpdate inherits the field from IncidentBase."""
    from dispatch.incident.priority.models import IncidentPriorityBase
    from dispatch.incident.severity.models import IncidentSeverityBase
    from dispatch.incident.type.models import IncidentTypeBase

    schema = IncidentUpdate(
        title="Test",
        description="Desc",
        incident_priority=IncidentPriorityBase(
            name="High", project={"name": "default"}, color="red"
        ),
        incident_severity=IncidentSeverityBase(
            name="High", project={"name": "default"}, color="red"
        ),
        incident_type=IncidentTypeBase(name="Security", project={"name": "default"}),
        external_reference_url="https://pagerduty.example.com/incidents/ABC",
    )
    assert schema.external_reference_url == "https://pagerduty.example.com/incidents/ABC"


def test_incident_factory_default_external_reference_url(session, incident):
    """Factory-created incidents default external_reference_url to None."""
    assert incident.external_reference_url is None


def test_incident_roundtrip_external_reference_url(session, incident):
    """Setting, clearing, and re-setting the field persists correctly."""
    url = "https://ext.example.com/abc"
    incident.external_reference_url = url
    session.flush()
    session.refresh(incident)
    assert incident.external_reference_url == url

    incident.external_reference_url = None
    session.flush()
    session.refresh(incident)
    assert incident.external_reference_url is None
