from dispatch.incident.models import (
    IncidentBase,
    IncidentCreate,
    IncidentRead,
    IncidentReadMinimal,
    IncidentUpdate,
)


def test_incident_model_has_external_reference_url(session, incident):
    """The SQLAlchemy model stores and returns the field."""
    assert hasattr(incident, "external_reference_url")
    assert incident.external_reference_url is None

    incident.external_reference_url = "https://jira.example.com/browse/INC-42"
    session.flush()
    session.refresh(incident)
    assert incident.external_reference_url == "https://jira.example.com/browse/INC-42"


def test_incident_external_reference_url_nullable(session, incident):
    """The column allows NULL values (field is optional)."""
    incident.external_reference_url = None
    session.flush()
    session.refresh(incident)
    assert incident.external_reference_url is None


def test_incident_base_schema_default():
    """IncidentBase defaults external_reference_url to None."""
    schema = IncidentBase(title="test", description="test")
    assert schema.external_reference_url is None


def test_incident_base_schema_with_value():
    """IncidentBase accepts an external_reference_url."""
    url = "https://example.com/ref"
    schema = IncidentBase(title="test", description="test", external_reference_url=url)
    assert schema.external_reference_url == url


def test_incident_create_schema_includes_field():
    """IncidentCreate inherits external_reference_url from IncidentBase."""
    url = "https://tickets.example.com/INC-1"
    schema = IncidentCreate(title="test", description="test", external_reference_url=url)
    assert schema.external_reference_url == url


def test_incident_create_schema_default():
    """IncidentCreate defaults external_reference_url to None."""
    schema = IncidentCreate(title="test", description="test")
    assert schema.external_reference_url is None


def test_incident_read_minimal_schema_includes_field():
    """IncidentReadMinimal inherits external_reference_url."""
    data = IncidentReadMinimal.model_json_schema()
    assert "external_reference_url" in data["properties"]


def test_incident_read_schema_includes_field():
    """IncidentRead inherits external_reference_url."""
    data = IncidentRead.model_json_schema()
    assert "external_reference_url" in data["properties"]


def test_incident_update_schema_includes_field():
    """IncidentUpdate inherits external_reference_url."""
    data = IncidentUpdate.model_json_schema()
    assert "external_reference_url" in data["properties"]


def test_incident_roundtrip_via_update(session, incident):
    """Setting external_reference_url through the update dict path works."""
    incident.external_reference_url = "https://example.com/old"
    session.flush()

    incident.external_reference_url = "https://example.com/new"
    session.flush()
    session.refresh(incident)
    assert incident.external_reference_url == "https://example.com/new"
