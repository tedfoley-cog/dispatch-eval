from dispatch.incident.models import (
    IncidentCreate,
    IncidentRead,
    IncidentReadMinimal,
    IncidentUpdate,
)


def test_incident_create_schema_with_external_reference_url():
    """Tests that IncidentCreate schema accepts external_reference_url."""
    schema = IncidentCreate(
        title="Test",
        description="Test description",
        external_reference_url="https://jira.example.com/browse/INC-123",
    )
    assert schema.external_reference_url == "https://jira.example.com/browse/INC-123"


def test_incident_create_schema_without_external_reference_url():
    """Tests that IncidentCreate schema defaults external_reference_url to None."""
    schema = IncidentCreate(
        title="Test",
        description="Test description",
    )
    assert schema.external_reference_url is None


def test_incident_update_schema_with_external_reference_url():
    """Tests that IncidentUpdate schema accepts external_reference_url."""
    schema = IncidentUpdate(
        title="Test",
        description="Test description",
        incident_priority={"name": "High", "project": {"name": "default"}},
        incident_severity={"name": "High", "project": {"name": "default"}},
        incident_type={"name": "Test", "project": {"name": "default"}},
        external_reference_url="https://pagerduty.com/incidents/P123ABC",
    )
    assert schema.external_reference_url == "https://pagerduty.com/incidents/P123ABC"


def test_incident_model_external_reference_url(session, incident):
    """Tests that the Incident model stores and retrieves external_reference_url."""
    incident.external_reference_url = "https://jira.example.com/browse/INC-456"
    session.add(incident)
    session.commit()

    from dispatch.incident.service import get

    fetched = get(db_session=session, incident_id=incident.id)
    assert fetched.external_reference_url == "https://jira.example.com/browse/INC-456"


def test_incident_model_external_reference_url_nullable(session, incident):
    """Tests that external_reference_url can be null."""
    assert incident.external_reference_url is None


def test_incident_read_schema_includes_external_reference_url(session, incident):
    """Tests that IncidentRead schema includes external_reference_url."""
    incident.external_reference_url = "https://example.com/ref"
    session.add(incident)
    session.commit()

    data = {
        "id": incident.id,
        "title": incident.title,
        "description": incident.description,
        "external_reference_url": incident.external_reference_url,
        "incident_priority": {
            "id": 1,
            "name": "High",
            "project": {"name": "default"},
            "color": None,
            "default": False,
            "description": None,
            "enabled": True,
            "page_commander": False,
            "view_order": 0,
        },
        "incident_severity": {
            "id": 1,
            "name": "High",
            "project": {"name": "default"},
            "color": None,
            "default": False,
            "description": None,
            "enabled": True,
            "view_order": 0,
        },
        "incident_type": {
            "id": 1,
            "name": "Test",
            "project": {"name": "default"},
            "description": None,
            "enabled": True,
            "exclude_from_metrics": False,
            "default": False,
            "visibility": None,
        },
        "project": {"name": "default"},
    }
    read_schema = IncidentRead(**data)
    assert read_schema.external_reference_url == "https://example.com/ref"


def test_incident_read_minimal_schema_includes_external_reference_url():
    """Tests that IncidentReadMinimal schema includes external_reference_url."""
    data = {
        "id": 1,
        "title": "Test",
        "description": "desc",
        "external_reference_url": "https://example.com/ref",
        "incident_priority": {
            "id": 1,
            "name": "High",
            "project": {"name": "default"},
            "color": None,
            "default": False,
            "description": None,
            "enabled": True,
            "page_commander": False,
            "view_order": 0,
        },
        "incident_severity": {
            "id": 1,
            "name": "High",
            "project": {"name": "default"},
            "color": None,
            "default": False,
            "description": None,
            "enabled": True,
            "view_order": 0,
        },
        "incident_type": {
            "id": 1,
            "name": "Test",
            "project": {"name": "default"},
            "description": None,
            "enabled": True,
            "exclude_from_metrics": False,
            "default": False,
            "visibility": None,
        },
        "project": {"name": "default"},
    }
    read_schema = IncidentReadMinimal(**data)
    assert read_schema.external_reference_url == "https://example.com/ref"
