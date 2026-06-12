from dispatch.incident.models import (
    IncidentBase,
    IncidentCreate,
    IncidentRead,
    IncidentReadMinimal,
)


def test_external_reference_url_field_on_model(session, incident):
    """Test that external_reference_url can be set on the Incident model."""
    assert incident.external_reference_url is None

    incident.external_reference_url = "https://jira.example.com/browse/INC-123"
    session.commit()

    from dispatch.incident.service import get

    refreshed = get(db_session=session, incident_id=incident.id)
    assert refreshed.external_reference_url == "https://jira.example.com/browse/INC-123"


def test_external_reference_url_in_base_schema():
    """Test that external_reference_url is accepted in the base schema and defaults to None."""
    schema = IncidentBase(
        title="Test",
        description="Test description",
    )
    assert schema.external_reference_url is None

    schema_with_url = IncidentBase(
        title="Test",
        description="Test description",
        external_reference_url="https://example.com/ref",
    )
    assert schema_with_url.external_reference_url == "https://example.com/ref"


def test_external_reference_url_in_create_schema():
    """Test that external_reference_url is accepted through IncidentCreate."""
    schema = IncidentCreate(
        title="Test incident with external ref",
        description="Testing external_reference_url on create",
        external_reference_url="https://pagerduty.example.com/incidents/P123",
    )
    assert schema.external_reference_url == "https://pagerduty.example.com/incidents/P123"


def test_external_reference_url_optional_in_create_schema():
    """Test that external_reference_url defaults to None when not provided."""
    schema = IncidentCreate(
        title="Test incident without external ref",
        description="Testing external_reference_url is optional",
    )
    assert schema.external_reference_url is None


def test_external_reference_url_persists_through_service_create(session, incident):
    """Test that external_reference_url is persisted when set directly on model (simulating service create)."""
    incident.external_reference_url = "https://pagerduty.example.com/incidents/P123"
    session.commit()

    from dispatch.incident.service import get

    refreshed = get(db_session=session, incident_id=incident.id)
    assert refreshed.external_reference_url == "https://pagerduty.example.com/incidents/P123"


def test_external_reference_url_in_read_schema(session, incident):
    """Test that external_reference_url is present in IncidentRead."""
    incident.external_reference_url = "https://example.com/ref/1"
    session.commit()

    schema = IncidentRead.from_orm(incident)
    assert schema.external_reference_url == "https://example.com/ref/1"


def test_external_reference_url_in_read_minimal_schema(session, incident):
    """Test that external_reference_url is present in IncidentReadMinimal."""
    incident.external_reference_url = "https://example.com/ref/2"
    session.commit()

    schema = IncidentReadMinimal.from_orm(incident)
    assert schema.external_reference_url == "https://example.com/ref/2"


def test_external_reference_url_nullable(session, incident):
    """Test that external_reference_url can be set back to None."""
    incident.external_reference_url = "https://example.com/ref"
    session.commit()

    incident.external_reference_url = None
    session.commit()

    from dispatch.incident.service import get

    refreshed = get(db_session=session, incident_id=incident.id)
    assert refreshed.external_reference_url is None


def test_external_reference_url_read_schema_none_default(session, incident):
    """Test that external_reference_url serializes as None when not set."""
    schema = IncidentRead.from_orm(incident)
    assert schema.external_reference_url is None
