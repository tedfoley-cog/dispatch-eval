from dispatch.incident.models import Incident, IncidentBase


def test_incident_has_external_reference_url_column(session, incident):
    """Tests that the Incident model has an external_reference_url column."""
    assert hasattr(incident, "external_reference_url")
    assert incident.external_reference_url is None


def test_incident_external_reference_url_set(session, incident):
    """Tests setting external_reference_url on an Incident."""
    url = "https://jira.example.com/browse/INC-123"
    incident.external_reference_url = url
    session.add(incident)
    session.commit()

    refreshed = session.query(Incident).filter(Incident.id == incident.id).first()
    assert refreshed.external_reference_url == url


def test_incident_external_reference_url_nullable(session, incident):
    """Tests that external_reference_url can be set back to None."""
    incident.external_reference_url = "https://example.com"
    session.add(incident)
    session.commit()

    incident.external_reference_url = None
    session.commit()

    refreshed = session.query(Incident).filter(Incident.id == incident.id).first()
    assert refreshed.external_reference_url is None


def test_incident_base_schema_external_reference_url_default():
    """Tests that IncidentBase schema defaults external_reference_url to None."""
    schema = IncidentBase(title="Test", description="Test description")
    assert schema.external_reference_url is None


def test_incident_base_schema_external_reference_url_set():
    """Tests that IncidentBase schema accepts an external_reference_url value."""
    url = "https://pagerduty.example.com/incidents/P123"
    schema = IncidentBase(title="Test", description="Test description", external_reference_url=url)
    assert schema.external_reference_url == url


def test_incident_read_includes_external_reference_url(session, incident):
    """Tests that IncidentRead serialization includes external_reference_url."""
    from dispatch.incident.models import IncidentRead

    incident.external_reference_url = "https://example.com/ref"
    session.add(incident)
    session.commit()

    read = IncidentRead.from_orm(incident)
    assert read.external_reference_url == "https://example.com/ref"


def test_incident_read_minimal_includes_external_reference_url(session, incident):
    """Tests that IncidentReadMinimal serialization includes external_reference_url."""
    from dispatch.incident.models import IncidentReadMinimal

    incident.external_reference_url = "https://example.com/ref-minimal"
    session.add(incident)
    session.commit()

    read = IncidentReadMinimal.from_orm(incident)
    assert read.external_reference_url == "https://example.com/ref-minimal"
