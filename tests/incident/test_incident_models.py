from dispatch.incident.models import (
    IncidentBase,
    IncidentCreate,
    IncidentRead,
    IncidentReadMinimal,
    IncidentUpdate,
)


def test_incident_model_external_reference_url_default(session, incident):
    """The column defaults to None when not set."""
    assert incident.external_reference_url is None


def test_incident_model_external_reference_url_set(session):
    """The column stores a URL string."""
    from tests.factories import IncidentFactory

    url = "https://jira.example.com/browse/INC-42"
    inc = IncidentFactory(external_reference_url=url)
    assert inc.external_reference_url == url


def test_incident_base_schema_accepts_url():
    """IncidentBase accepts external_reference_url."""
    data = IncidentBase(
        title="test",
        description="desc",
        external_reference_url="https://example.com",
    )
    assert data.external_reference_url == "https://example.com"


def test_incident_base_schema_defaults_none():
    """IncidentBase defaults external_reference_url to None."""
    data = IncidentBase(title="test", description="desc")
    assert data.external_reference_url is None


def test_incident_create_schema_accepts_url():
    """IncidentCreate passes through external_reference_url."""
    data = IncidentCreate(
        title="test",
        description="desc",
        external_reference_url="https://example.com/ref",
    )
    assert data.external_reference_url == "https://example.com/ref"


def test_incident_update_schema_round_trip():
    """IncidentUpdate includes external_reference_url in serialization."""
    from dispatch.incident.priority.models import IncidentPriorityBase
    from dispatch.incident.severity.models import IncidentSeverityBase
    from dispatch.incident.type.models import IncidentTypeBase

    data = IncidentUpdate(
        title="test",
        description="desc",
        incident_priority=IncidentPriorityBase(name="Low", project=None),
        incident_severity=IncidentSeverityBase(name="Low", project=None),
        incident_type=IncidentTypeBase(name="Test", project=None),
        external_reference_url="https://ref.example.com",
    )
    payload = data.dict()
    assert payload["external_reference_url"] == "https://ref.example.com"


def test_incident_read_minimal_includes_field():
    """IncidentReadMinimal exposes external_reference_url."""
    assert "external_reference_url" in IncidentReadMinimal.model_fields


def test_incident_read_includes_field():
    """IncidentRead exposes external_reference_url."""
    assert "external_reference_url" in IncidentRead.model_fields
