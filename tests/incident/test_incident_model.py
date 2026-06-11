from dispatch.incident.models import (
    Incident,
    IncidentBase,
    IncidentCreate,
    IncidentRead,
    IncidentReadMinimal,
    IncidentUpdate,
)


def test_incident_external_reference_url_column_default(session, incident):
    """Tests that external_reference_url defaults to None on the SQLAlchemy model."""
    assert incident.external_reference_url is None


def test_incident_external_reference_url_column_set(session):
    """Tests that external_reference_url can be persisted on the SQLAlchemy model."""
    from tests.factories import IncidentFactory

    url = "https://external-tracker.example.com/INC-123"
    inc = IncidentFactory(external_reference_url=url)
    assert inc.external_reference_url == url

    # Re-query to confirm persistence
    refreshed = session.query(Incident).filter(Incident.id == inc.id).first()
    assert refreshed.external_reference_url == url


def test_incident_base_schema_defaults():
    """Tests that the Pydantic base schema allows external_reference_url as optional."""
    data = IncidentBase(title="Test", description="desc")
    assert data.external_reference_url is None


def test_incident_base_schema_with_url():
    """Tests that external_reference_url can be set on the base schema."""
    url = "https://jira.example.com/browse/INC-456"
    data = IncidentBase(title="Test", description="desc", external_reference_url=url)
    assert data.external_reference_url == url


def test_incident_create_schema_with_url():
    """Tests that IncidentCreate accepts external_reference_url."""
    url = "https://pagerduty.example.com/incidents/P123"
    data = IncidentCreate(
        title="Test incident",
        description="description",
        external_reference_url=url,
    )
    assert data.external_reference_url == url


def test_incident_create_schema_without_url():
    """Tests that IncidentCreate works without external_reference_url."""
    data = IncidentCreate(title="Test incident", description="description")
    assert data.external_reference_url is None


def test_incident_update_schema_with_url():
    """Tests that IncidentUpdate accepts external_reference_url."""
    from dispatch.incident.priority.models import IncidentPriorityBase
    from dispatch.incident.severity.models import IncidentSeverityBase
    from dispatch.incident.type.models import IncidentTypeBase

    url = "https://example.com/ref/789"
    data = IncidentUpdate(
        title="Updated",
        description="Updated desc",
        external_reference_url=url,
        incident_priority=IncidentPriorityBase(name="high"),
        incident_severity=IncidentSeverityBase(name="high"),
        incident_type=IncidentTypeBase(name="security"),
    )
    assert data.external_reference_url == url


def test_incident_update_schema_without_url():
    """Tests that IncidentUpdate works without external_reference_url."""
    from dispatch.incident.priority.models import IncidentPriorityBase
    from dispatch.incident.severity.models import IncidentSeverityBase
    from dispatch.incident.type.models import IncidentTypeBase

    data = IncidentUpdate(
        title="Updated",
        description="Updated desc",
        incident_priority=IncidentPriorityBase(name="high"),
        incident_severity=IncidentSeverityBase(name="high"),
        incident_type=IncidentTypeBase(name="security"),
    )
    assert data.external_reference_url is None


def test_incident_read_minimal_schema_includes_field():
    """Tests that IncidentReadMinimal includes external_reference_url in its schema."""
    schema = IncidentReadMinimal.model_json_schema()
    assert "external_reference_url" in schema["properties"]


def test_incident_read_schema_includes_field():
    """Tests that IncidentRead includes external_reference_url in its schema."""
    schema = IncidentRead.model_json_schema()
    assert "external_reference_url" in schema["properties"]
