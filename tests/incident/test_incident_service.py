def test_get(session, incident):
    from dispatch.incident.service import get

    t_incident = get(db_session=session, incident_id=incident.id)
    assert t_incident.id == incident.id


def test_get_by_name(session, incident):
    from dispatch.incident.service import get_by_name

    t_incident = get_by_name(
        db_session=session,
        project_id=incident.project.id,
        name=incident.name,
    )
    assert t_incident.id == incident.id


def test_external_reference_url_default_none(session, incident):
    """The field defaults to None when not explicitly set."""
    from dispatch.incident.service import get

    t_incident = get(db_session=session, incident_id=incident.id)
    assert t_incident.external_reference_url is None


def test_external_reference_url_set_on_model(session, incident):
    """The field can be set directly on the ORM model and persisted."""
    url = "https://jira.example.com/browse/INC-42"
    incident.external_reference_url = url
    session.commit()

    from dispatch.incident.service import get

    t_incident = get(db_session=session, incident_id=incident.id)
    assert t_incident.external_reference_url == url


def test_external_reference_url_in_pydantic_read(session, incident):
    """The field is exposed in the IncidentRead Pydantic schema."""
    from dispatch.incident.models import IncidentRead

    url = "https://jira.example.com/browse/INC-100"
    incident.external_reference_url = url
    session.commit()

    schema = IncidentRead.from_orm(incident)
    assert schema.external_reference_url == url


def test_external_reference_url_in_pydantic_read_minimal(session, incident):
    """The field is exposed in the IncidentReadMinimal Pydantic schema."""
    from dispatch.incident.models import IncidentReadMinimal

    url = "https://jira.example.com/browse/INC-101"
    incident.external_reference_url = url
    session.commit()

    schema = IncidentReadMinimal.from_orm(incident)
    assert schema.external_reference_url == url


def test_external_reference_url_in_pydantic_create():
    """IncidentCreate accepts the external_reference_url field."""
    from dispatch.incident.models import IncidentCreate

    url = "https://external-tracker.example.com/issue/99"
    data = IncidentCreate(
        title="Test incident",
        description="Test description",
        external_reference_url=url,
    )
    assert data.external_reference_url == url


def test_external_reference_url_in_pydantic_create_defaults_none():
    """IncidentCreate defaults external_reference_url to None."""
    from dispatch.incident.models import IncidentCreate

    data = IncidentCreate(
        title="Test incident",
        description="Test description",
    )
    assert data.external_reference_url is None


def test_external_reference_url_in_pydantic_update():
    """IncidentUpdate accepts the external_reference_url field."""
    from dispatch.incident.models import IncidentUpdate

    url = "https://external-tracker.example.com/issue/200"
    data = IncidentUpdate(
        title="Updated incident",
        description="Updated description",
        external_reference_url=url,
        incident_priority={"name": "High", "project": {"name": "default"}},
        incident_severity={"name": "High", "project": {"name": "default"}},
        incident_type={"name": "Default", "project": {"name": "default"}},
    )
    assert data.external_reference_url == url
