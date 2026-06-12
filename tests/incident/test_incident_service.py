def test_get(session, incident):
    from dispatch.incident.service import get

    t_incident = get(db_session=session, incident_id=incident.id)
    assert t_incident.id == incident.id


def test_get_by_name(session, incident):
    from dispatch.incident.service import get_by_name

    t_incident = get_by_name(db_session=session, project_id=incident.project.id, name=incident.name)
    assert t_incident.name == incident.name


def test_external_reference_url_default_none(session, incident):
    """Tests that external_reference_url defaults to None."""
    from dispatch.incident.service import get

    t_incident = get(db_session=session, incident_id=incident.id)
    assert t_incident.external_reference_url is None


def test_external_reference_url_set_on_model(session, incident):
    """Tests that external_reference_url can be set directly on the model."""
    incident.external_reference_url = "https://example.com/ref/123"
    session.commit()

    from dispatch.incident.service import get

    t_incident = get(db_session=session, incident_id=incident.id)
    assert t_incident.external_reference_url == "https://example.com/ref/123"


def test_external_reference_url_in_pydantic_read(session, incident):
    """Tests that external_reference_url is present in the IncidentRead schema."""
    from dispatch.incident.models import IncidentBase

    schema = IncidentBase(
        title="Test",
        description="Test desc",
        external_reference_url="https://example.com/ticket/1",
    )
    assert schema.external_reference_url == "https://example.com/ticket/1"


def test_external_reference_url_optional_in_pydantic(session):
    """Tests that external_reference_url is optional in the Pydantic schema."""
    from dispatch.incident.models import IncidentBase

    schema = IncidentBase(title="Test", description="Test desc")
    assert schema.external_reference_url is None


def test_external_reference_url_in_update(session, incident):
    """Tests that external_reference_url flows through update."""
    incident.external_reference_url = "https://example.com/ref/456"
    session.commit()

    from dispatch.incident.service import get

    t_incident = get(db_session=session, incident_id=incident.id)
    assert t_incident.external_reference_url == "https://example.com/ref/456"

    # Update to a new value
    t_incident.external_reference_url = "https://example.com/ref/789"
    session.commit()

    t_incident = get(db_session=session, incident_id=incident.id)
    assert t_incident.external_reference_url == "https://example.com/ref/789"


def test_external_reference_url_clearable(session, incident):
    """Tests that external_reference_url can be cleared (set to None)."""
    incident.external_reference_url = "https://example.com/ref/123"
    session.commit()

    incident.external_reference_url = None
    session.commit()

    from dispatch.incident.service import get

    t_incident = get(db_session=session, incident_id=incident.id)
    assert t_incident.external_reference_url is None
