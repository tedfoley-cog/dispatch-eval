from dispatch.incident.models import (
    Incident,
    IncidentCreate,
    IncidentRead,
    IncidentReadMinimal,
    IncidentUpdate,
)


def test_incident_model_external_reference_url_default(session, incident):
    """Tests that external_reference_url defaults to None on the SQLAlchemy model."""
    assert incident.external_reference_url is None


def test_incident_model_external_reference_url_set(session, incident):
    """Tests that external_reference_url can be set on the SQLAlchemy model."""
    url = "https://external-tracker.example.com/issue/123"
    incident.external_reference_url = url
    session.commit()

    refreshed = session.query(Incident).filter(Incident.id == incident.id).first()
    assert refreshed.external_reference_url == url


def test_incident_create_schema_without_external_reference_url():
    """Tests that IncidentCreate works without external_reference_url."""
    schema = IncidentCreate(title="Test", description="desc")
    assert schema.external_reference_url is None


def test_incident_create_schema_with_external_reference_url():
    """Tests that IncidentCreate accepts external_reference_url."""
    url = "https://jira.example.com/browse/INC-42"
    schema = IncidentCreate(title="Test", description="desc", external_reference_url=url)
    assert schema.external_reference_url == url


def test_incident_update_schema_with_external_reference_url():
    """Tests that IncidentUpdate accepts external_reference_url."""
    url = "https://jira.example.com/browse/INC-99"
    schema = IncidentUpdate(
        title="Test",
        description="desc",
        incident_priority={"name": "High"},
        incident_severity={"name": "High"},
        incident_type={"name": "Default"},
        external_reference_url=url,
    )
    assert schema.external_reference_url == url


def test_incident_update_schema_without_external_reference_url():
    """Tests that IncidentUpdate works without external_reference_url."""
    schema = IncidentUpdate(
        title="Test",
        description="desc",
        incident_priority={"name": "High"},
        incident_severity={"name": "High"},
        incident_type={"name": "Default"},
    )
    assert schema.external_reference_url is None


def test_incident_read_schema_includes_external_reference_url(session, incident):
    """Tests that IncidentRead serializes external_reference_url."""
    url = "https://external.example.com/ref/1"
    incident.external_reference_url = url
    session.commit()

    read_model = IncidentRead.from_orm(incident)
    assert read_model.external_reference_url == url


def test_incident_read_minimal_schema_includes_external_reference_url(session, incident):
    """Tests that IncidentReadMinimal serializes external_reference_url."""
    url = "https://external.example.com/ref/2"
    incident.external_reference_url = url
    session.commit()

    read_model = IncidentReadMinimal.from_orm(incident)
    assert read_model.external_reference_url == url


def test_incident_read_schema_external_reference_url_none(session, incident):
    """Tests that IncidentRead handles None external_reference_url."""
    read_model = IncidentRead.from_orm(incident)
    assert read_model.external_reference_url is None
