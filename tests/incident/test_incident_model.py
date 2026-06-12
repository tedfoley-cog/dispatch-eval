from dispatch.incident.models import (
    Incident,
    IncidentBase,
    IncidentCreate,
    IncidentUpdate,
)
from tests.factories import IncidentFactory


def test_incident_model_external_reference_url_default(session):
    """Tests that external_reference_url defaults to None on the SQLAlchemy model."""
    incident = IncidentFactory()
    assert incident.external_reference_url is None


def test_incident_model_external_reference_url_set(session):
    """Tests that external_reference_url can be set on the SQLAlchemy model."""
    url = "https://external-tracker.example.com/issues/123"
    incident = IncidentFactory(external_reference_url=url)
    assert incident.external_reference_url == url


def test_incident_model_external_reference_url_persists(session):
    """Tests that external_reference_url persists through a flush/query cycle."""
    url = "https://jira.example.com/browse/INC-456"
    incident = IncidentFactory(external_reference_url=url)
    session.flush()

    fetched = session.query(Incident).filter(Incident.id == incident.id).first()
    assert fetched.external_reference_url == url


def test_incident_model_external_reference_url_update(session):
    """Tests that external_reference_url can be updated on an existing incident."""
    incident = IncidentFactory()
    session.flush()

    incident.external_reference_url = "https://example.com/updated"
    session.flush()

    fetched = session.query(Incident).filter(Incident.id == incident.id).first()
    assert fetched.external_reference_url == "https://example.com/updated"


def test_incident_base_schema_external_reference_url_default():
    """Tests that IncidentBase schema defaults external_reference_url to None."""
    schema = IncidentBase(title="Test", description="A test incident")
    assert schema.external_reference_url is None


def test_incident_base_schema_external_reference_url_set():
    """Tests that IncidentBase schema accepts external_reference_url."""
    url = "https://external.example.com/ref/1"
    schema = IncidentBase(title="Test", description="A test incident", external_reference_url=url)
    assert schema.external_reference_url == url


def test_incident_create_schema_external_reference_url():
    """Tests that IncidentCreate schema supports external_reference_url."""
    url = "https://pagerduty.example.com/incidents/P123"
    schema = IncidentCreate(
        title="Test Incident",
        description="Test description",
        external_reference_url=url,
    )
    assert schema.external_reference_url == url


def test_incident_create_schema_external_reference_url_omitted():
    """Tests that IncidentCreate schema works without external_reference_url."""
    schema = IncidentCreate(
        title="Test Incident",
        description="Test description",
    )
    assert schema.external_reference_url is None


def test_incident_update_schema_external_reference_url():
    """Tests that IncidentUpdate schema supports external_reference_url."""
    from dispatch.incident.priority.models import IncidentPriorityBase
    from dispatch.incident.severity.models import IncidentSeverityBase
    from dispatch.incident.type.models import IncidentTypeBase

    url = "https://tracker.example.com/item/789"
    schema = IncidentUpdate(
        title="Updated Incident",
        description="Updated description",
        incident_priority=IncidentPriorityBase(name="Low", project=None),
        incident_severity=IncidentSeverityBase(name="Low", project=None),
        incident_type=IncidentTypeBase(name="Default", project=None),
        external_reference_url=url,
    )
    assert schema.external_reference_url == url


def test_incident_base_schema_serialization():
    """Tests that external_reference_url round-trips through dict serialization."""
    url = "https://external.example.com/ref/42"
    schema = IncidentBase(title="Test", description="Test desc", external_reference_url=url)
    data = schema.dict()
    assert data["external_reference_url"] == url


def test_incident_base_schema_serialization_none():
    """Tests that external_reference_url serializes as None when not set."""
    schema = IncidentBase(title="Test", description="Test desc")
    data = schema.dict()
    assert data["external_reference_url"] is None
