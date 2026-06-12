from dispatch.incident.models import (
    Incident,
    IncidentBase,
    IncidentRead,
    IncidentReadMinimal,
)


def test_incident_model_has_external_reference_url(session, incident):
    """Tests that the Incident model has the external_reference_url column."""
    assert hasattr(incident, "external_reference_url")
    assert incident.external_reference_url is None


def test_incident_model_stores_external_reference_url(session, incident):
    """Tests that the Incident model can persist external_reference_url."""
    url = "https://jira.example.com/browse/INC-123"
    incident.external_reference_url = url
    session.add(incident)
    session.commit()

    refreshed = session.query(Incident).filter(Incident.id == incident.id).first()
    assert refreshed.external_reference_url == url


def test_incident_model_external_reference_url_nullable(session, incident):
    """Tests that external_reference_url can be set back to None."""
    incident.external_reference_url = "https://example.com"
    session.add(incident)
    session.commit()

    incident.external_reference_url = None
    session.add(incident)
    session.commit()

    refreshed = session.query(Incident).filter(Incident.id == incident.id).first()
    assert refreshed.external_reference_url is None


def test_incident_base_schema_external_reference_url_optional():
    """Tests that external_reference_url is optional on IncidentBase."""
    schema = IncidentBase(title="Test", description="Test description")
    assert schema.external_reference_url is None


def test_incident_base_schema_external_reference_url_set():
    """Tests that external_reference_url can be set on IncidentBase."""
    url = "https://jira.example.com/browse/INC-456"
    schema = IncidentBase(title="Test", description="Test description", external_reference_url=url)
    assert schema.external_reference_url == url


def test_incident_read_schema_includes_external_reference_url(session, incident):
    """Tests that IncidentRead includes external_reference_url."""
    incident.external_reference_url = "https://example.com/ref"
    session.add(incident)
    session.commit()

    read_schema = IncidentRead.from_orm(incident)
    assert read_schema.external_reference_url == "https://example.com/ref"


def test_incident_read_minimal_schema_includes_external_reference_url(session, incident):
    """Tests that IncidentReadMinimal includes external_reference_url."""
    incident.external_reference_url = "https://example.com/ref"
    session.add(incident)
    session.commit()

    read_schema = IncidentReadMinimal.from_orm(incident)
    assert read_schema.external_reference_url == "https://example.com/ref"
