"""Tests for the Incident model's external_reference_url field."""
from tests.factories import IncidentFactory


def test_incident_external_reference_url_default_none(session):
    """The field defaults to None when not provided."""
    incident = IncidentFactory()
    assert incident.external_reference_url is None


def test_incident_external_reference_url_set_on_create(session):
    """The field can be set at factory/create time."""
    url = "https://jira.example.com/browse/INC-123"
    incident = IncidentFactory(external_reference_url=url)
    assert incident.external_reference_url == url


def test_incident_external_reference_url_update(session):
    """The field can be updated on an existing incident."""
    incident = IncidentFactory()
    assert incident.external_reference_url is None

    incident.external_reference_url = "https://jira.example.com/browse/INC-456"
    session.add(incident)
    session.flush()
    assert incident.external_reference_url == "https://jira.example.com/browse/INC-456"


def test_incident_external_reference_url_clear(session):
    """The field can be cleared (set back to None)."""
    incident = IncidentFactory(external_reference_url="https://example.com/ref")
    assert incident.external_reference_url is not None

    incident.external_reference_url = None
    session.add(incident)
    session.flush()
    assert incident.external_reference_url is None


def test_incident_pydantic_base_includes_external_reference_url():
    """IncidentBase schema exposes external_reference_url."""
    from dispatch.incident.models import IncidentBase

    fields = IncidentBase.model_fields
    assert "external_reference_url" in fields


def test_incident_pydantic_create_includes_external_reference_url():
    """IncidentCreate schema inherits external_reference_url."""
    from dispatch.incident.models import IncidentCreate

    fields = IncidentCreate.model_fields
    assert "external_reference_url" in fields


def test_incident_pydantic_update_includes_external_reference_url():
    """IncidentUpdate schema inherits external_reference_url."""
    from dispatch.incident.models import IncidentUpdate

    fields = IncidentUpdate.model_fields
    assert "external_reference_url" in fields


def test_incident_pydantic_read_includes_external_reference_url():
    """IncidentRead schema inherits external_reference_url."""
    from dispatch.incident.models import IncidentRead

    fields = IncidentRead.model_fields
    assert "external_reference_url" in fields


def test_incident_pydantic_read_minimal_includes_external_reference_url():
    """IncidentReadMinimal schema inherits external_reference_url."""
    from dispatch.incident.models import IncidentReadMinimal

    fields = IncidentReadMinimal.model_fields
    assert "external_reference_url" in fields


def test_incident_pydantic_base_round_trip():
    """IncidentBase can serialize/deserialize with external_reference_url."""
    from dispatch.incident.models import IncidentBase

    data = {
        "title": "Test Incident",
        "description": "Something happened",
        "external_reference_url": "https://example.com/ref",
    }
    obj = IncidentBase(**data)
    assert obj.external_reference_url == "https://example.com/ref"

    dumped = obj.model_dump()
    assert dumped["external_reference_url"] == "https://example.com/ref"


def test_incident_pydantic_base_external_reference_url_optional():
    """external_reference_url defaults to None when omitted."""
    from dispatch.incident.models import IncidentBase

    obj = IncidentBase(title="Test", description="desc")
    assert obj.external_reference_url is None
