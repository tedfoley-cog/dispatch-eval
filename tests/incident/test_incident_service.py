from tests.factories import IncidentFactory


def test_get(session, incident):
    from dispatch.incident.service import get

    t_incident = get(db_session=session, incident_id=incident.id)
    assert t_incident.id == incident.id


def test_external_reference_url_default_none(session, incident):
    """The field defaults to None when not explicitly set."""
    from dispatch.incident.service import get

    t_incident = get(db_session=session, incident_id=incident.id)
    assert t_incident.external_reference_url is None


def test_external_reference_url_persists(session):
    """The field round-trips through the database."""
    url = "https://jira.example.com/browse/INC-42"
    incident = IncidentFactory(external_reference_url=url)
    session.flush()

    from dispatch.incident.service import get

    t_incident = get(db_session=session, incident_id=incident.id)
    assert t_incident.external_reference_url == url


def test_external_reference_url_update_direct(session, incident):
    """The field can be set and committed directly on the ORM model."""
    url = "https://pagerduty.example.com/incidents/P123"
    incident.external_reference_url = url
    session.commit()

    from dispatch.incident.service import get

    t_incident = get(db_session=session, incident_id=incident.id)
    assert t_incident.external_reference_url == url


def test_external_reference_url_cleared(session):
    """The field can be set back to None."""
    url = "https://jira.example.com/browse/INC-99"
    incident = IncidentFactory(external_reference_url=url)
    session.flush()
    assert incident.external_reference_url == url

    incident.external_reference_url = None
    session.commit()

    from dispatch.incident.service import get

    t_incident = get(db_session=session, incident_id=incident.id)
    assert t_incident.external_reference_url is None


def test_external_reference_url_pydantic_schema():
    """IncidentBase and its subclasses accept and serialize the field."""
    from dispatch.incident.models import IncidentBase

    data = IncidentBase(
        title="Test",
        description="Test description",
        external_reference_url="https://example.com",
    )
    assert data.external_reference_url == "https://example.com"


def test_external_reference_url_pydantic_schema_optional():
    """The field is optional and defaults to None."""
    from dispatch.incident.models import IncidentBase

    data = IncidentBase(
        title="Test",
        description="Test description",
    )
    assert data.external_reference_url is None


def test_external_reference_url_in_create_schema():
    """IncidentCreate accepts external_reference_url."""
    from dispatch.incident.models import IncidentCreate

    data = IncidentCreate(
        title="Test",
        description="Test description",
        external_reference_url="https://example.com/ref",
    )
    assert data.external_reference_url == "https://example.com/ref"


def test_external_reference_url_in_update_schema():
    """IncidentUpdate accepts external_reference_url."""
    from dispatch.incident.models import IncidentUpdate

    data = IncidentUpdate(
        title="Test",
        description="Test description",
        incident_priority={"name": "Low"},
        incident_severity={"name": "Low"},
        incident_type={"name": "Default"},
        external_reference_url="https://example.com/update",
    )
    assert data.external_reference_url == "https://example.com/update"


def test_external_reference_url_read_schema(session):
    """IncidentRead includes the field when populated."""
    from dispatch.incident.models import IncidentRead

    url = "https://ext.example.com/ref"
    incident = IncidentFactory(external_reference_url=url)
    session.flush()

    read = IncidentRead.from_orm(incident)
    assert read.external_reference_url == url
