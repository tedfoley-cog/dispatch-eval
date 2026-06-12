def test_get(session, incident):
    from dispatch.incident.service import get

    t_incident = get(db_session=session, incident_id=incident.id)
    assert t_incident.id == incident.id


def test_get_by_name(session, incident):
    from dispatch.incident.service import get_by_name

    t_incident = get_by_name(
        db_session=session, project_id=incident.project.id, name=incident.name
    )
    assert t_incident.name == incident.name


def test_get_all(session, incidents):
    from dispatch.incident.service import get_all

    t_incidents = get_all(db_session=session, project_id=incidents[0].project.id).all()
    assert t_incidents


def test_external_reference_url_default_none(session, incident):
    """The external_reference_url field defaults to None when not provided."""
    assert incident.external_reference_url is None


def test_external_reference_url_set_on_model(session):
    """The external_reference_url field can be set directly on the model."""
    from tests.factories import IncidentFactory

    url = "https://jira.example.com/browse/INC-1234"
    incident = IncidentFactory(external_reference_url=url)
    assert incident.external_reference_url == url


def test_external_reference_url_persists(session):
    """The external_reference_url field round-trips through the database."""
    from dispatch.incident.service import get
    from tests.factories import IncidentFactory

    url = "https://jira.example.com/browse/INC-5678"
    incident = IncidentFactory(external_reference_url=url)
    session.expire(incident)

    fetched = get(db_session=session, incident_id=incident.id)
    assert fetched.external_reference_url == url


def test_external_reference_url_in_pydantic_read(session):
    """The external_reference_url field is exposed in the IncidentRead schema."""
    from dispatch.incident.models import IncidentRead

    fields = IncidentRead.model_fields
    assert "external_reference_url" in fields


def test_external_reference_url_in_pydantic_create(session):
    """The external_reference_url field is exposed in the IncidentCreate schema."""
    from dispatch.incident.models import IncidentCreate

    fields = IncidentCreate.model_fields
    assert "external_reference_url" in fields


def test_external_reference_url_in_pydantic_update(session):
    """The external_reference_url field is exposed in the IncidentUpdate schema."""
    from dispatch.incident.models import IncidentUpdate

    fields = IncidentUpdate.model_fields
    assert "external_reference_url" in fields


def test_external_reference_url_in_pydantic_read_minimal(session):
    """The external_reference_url field is exposed in the IncidentReadMinimal schema."""
    from dispatch.incident.models import IncidentReadMinimal

    fields = IncidentReadMinimal.model_fields
    assert "external_reference_url" in fields


def test_update_external_reference_url(session, incident):
    """The external_reference_url field can be updated and persisted."""
    from dispatch.incident.service import get

    url = "https://pagerduty.example.com/incidents/P123"
    incident.external_reference_url = url
    session.commit()
    session.expire(incident)

    fetched = get(db_session=session, incident_id=incident.id)
    assert fetched.external_reference_url == url
