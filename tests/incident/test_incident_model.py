from dispatch.incident.models import (
    IncidentBase,
    IncidentCreate,
    IncidentRead,
    IncidentReadMinimal,
    IncidentUpdate,
)


def test_incident_external_reference_url_column(session, incident):
    """Tests that the external_reference_url column exists and defaults to None."""
    assert hasattr(incident, "external_reference_url")
    assert incident.external_reference_url is None


def test_incident_external_reference_url_set(session, incident):
    """Tests that external_reference_url can be set and persisted."""
    url = "https://jira.example.com/browse/INC-123"
    incident.external_reference_url = url
    session.add(incident)
    session.flush()

    from dispatch.incident.service import get

    refreshed = get(db_session=session, incident_id=incident.id)
    assert refreshed.external_reference_url == url


def test_incident_external_reference_url_nullable(session, incident):
    """Tests that external_reference_url can be explicitly set to None."""
    incident.external_reference_url = "https://example.com"
    session.add(incident)
    session.flush()

    incident.external_reference_url = None
    session.add(incident)
    session.flush()

    from dispatch.incident.service import get

    refreshed = get(db_session=session, incident_id=incident.id)
    assert refreshed.external_reference_url is None


def test_incident_base_schema_external_reference_url_default():
    """Tests that IncidentBase schema has external_reference_url defaulting to None."""
    schema = IncidentBase(title="Test", description="Test desc")
    assert schema.external_reference_url is None


def test_incident_base_schema_external_reference_url_set():
    """Tests that IncidentBase schema accepts external_reference_url."""
    url = "https://jira.example.com/browse/INC-456"
    schema = IncidentBase(title="Test", description="Test desc", external_reference_url=url)
    assert schema.external_reference_url == url


def test_incident_create_schema_inherits_field():
    """Tests that IncidentCreate schema inherits external_reference_url."""
    url = "https://pagerduty.example.com/incidents/P123"
    schema = IncidentCreate(
        title="Test",
        description="Test desc",
        external_reference_url=url,
    )
    assert schema.external_reference_url == url


def test_incident_read_schema_includes_field():
    """Tests that IncidentRead schema includes external_reference_url."""
    data = {
        "id": 1,
        "title": "Test",
        "description": "Test desc",
        "incident_priority": {"id": 1, "name": "Low", "project": {"name": "default"}},
        "incident_severity": {"id": 1, "name": "Low", "project": {"name": "default"}},
        "incident_type": {"id": 1, "name": "Default", "project": {"name": "default"}},
        "project": {"name": "default"},
        "external_reference_url": "https://example.com/ref",
    }
    schema = IncidentRead(**data)
    assert schema.external_reference_url == "https://example.com/ref"


def test_incident_read_schema_external_reference_url_none():
    """Tests that IncidentRead schema allows external_reference_url to be None."""
    data = {
        "id": 1,
        "title": "Test",
        "description": "Test desc",
        "incident_priority": {"id": 1, "name": "Low", "project": {"name": "default"}},
        "incident_severity": {"id": 1, "name": "Low", "project": {"name": "default"}},
        "incident_type": {"id": 1, "name": "Default", "project": {"name": "default"}},
        "project": {"name": "default"},
    }
    schema = IncidentRead(**data)
    assert schema.external_reference_url is None


def test_incident_update_schema_includes_field():
    """Tests that IncidentUpdate schema includes external_reference_url."""
    url = "https://servicenow.example.com/nav_to.do?uri=incident.do?sys_id=abc"
    data = {
        "title": "Test",
        "description": "Test desc",
        "incident_priority": {"id": 1, "name": "Low", "project": {"name": "default"}},
        "incident_severity": {"id": 1, "name": "Low", "project": {"name": "default"}},
        "incident_type": {"id": 1, "name": "Default", "project": {"name": "default"}},
        "external_reference_url": url,
    }
    schema = IncidentUpdate(**data)
    assert schema.external_reference_url == url


def test_incident_read_minimal_schema_includes_field():
    """Tests that IncidentReadMinimal schema includes external_reference_url."""
    data = {
        "id": 1,
        "title": "Test",
        "description": "Test desc",
        "incident_priority": {"id": 1, "name": "Low"},
        "incident_severity": {"id": 1, "name": "Low"},
        "incident_type": {"id": 1, "name": "Default"},
        "project": {"name": "default"},
        "external_reference_url": "https://example.com/ref",
    }
    schema = IncidentReadMinimal(**data)
    assert schema.external_reference_url == "https://example.com/ref"
