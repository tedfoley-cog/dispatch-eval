"""Tests for the Incident model external_reference_url field."""

from tests.factories import IncidentFactory


def test_incident_external_reference_url_default_none(session):
    """Test that external_reference_url defaults to None."""
    incident = IncidentFactory()
    assert incident.external_reference_url is None


def test_incident_external_reference_url_set_on_create(session):
    """Test that external_reference_url can be set during creation."""
    url = "https://example.com/ticket/123"
    incident = IncidentFactory(external_reference_url=url)
    assert incident.external_reference_url == url


def test_incident_external_reference_url_update(session):
    """Test that external_reference_url can be updated."""
    incident = IncidentFactory()
    assert incident.external_reference_url is None

    url = "https://jira.example.com/browse/INC-456"
    incident.external_reference_url = url
    session.commit()
    session.refresh(incident)
    assert incident.external_reference_url == url


def test_incident_external_reference_url_nullable(session):
    """Test that external_reference_url can be set back to None."""
    url = "https://example.com/ref/789"
    incident = IncidentFactory(external_reference_url=url)
    assert incident.external_reference_url == url

    incident.external_reference_url = None
    session.commit()
    session.refresh(incident)
    assert incident.external_reference_url is None


def test_incident_external_reference_url_pydantic_create():
    """Test that IncidentCreate schema accepts external_reference_url."""
    from dispatch.incident.models import IncidentCreate

    data = IncidentCreate(
        title="Test Incident",
        description="A test incident",
        external_reference_url="https://example.com/ref/100",
    )
    assert data.external_reference_url == "https://example.com/ref/100"


def test_incident_external_reference_url_pydantic_create_optional():
    """Test that IncidentCreate schema allows omitting external_reference_url."""
    from dispatch.incident.models import IncidentCreate

    data = IncidentCreate(
        title="Test Incident",
        description="A test incident",
    )
    assert data.external_reference_url is None


def test_incident_external_reference_url_pydantic_update():
    """Test that IncidentUpdate schema accepts external_reference_url."""
    from dispatch.incident.models import IncidentUpdate
    from dispatch.incident.priority.models import IncidentPriorityBase
    from dispatch.incident.severity.models import IncidentSeverityBase
    from dispatch.incident.type.models import IncidentTypeBase

    data = IncidentUpdate(
        title="Test Incident",
        description="A test incident",
        external_reference_url="https://example.com/ref/200",
        incident_priority=IncidentPriorityBase(name="Low", project=None),
        incident_severity=IncidentSeverityBase(name="Low", project=None),
        incident_type=IncidentTypeBase(name="Test", project=None),
    )
    assert data.external_reference_url == "https://example.com/ref/200"


def test_incident_external_reference_url_pydantic_read(session):
    """Test that IncidentRead schema includes external_reference_url."""
    from dispatch.incident.models import IncidentRead

    assert "external_reference_url" in IncidentRead.model_fields


def test_incident_external_reference_url_pydantic_read_minimal(session):
    """Test that IncidentReadMinimal schema includes external_reference_url."""
    from dispatch.incident.models import IncidentReadMinimal

    assert "external_reference_url" in IncidentReadMinimal.model_fields
