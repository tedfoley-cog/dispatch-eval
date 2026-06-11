from dispatch.incident.enums import IncidentStatus


def test_get_open_incident_count_returns_results(session, project, user, organization):
    """The view function returns open-incident counts per project."""
    from dispatch.incident.views import get_open_incident_count
    from tests.factories import IncidentFactory

    project.organization = organization
    session.add(project)
    session.commit()

    IncidentFactory(project=project, status=IncidentStatus.active)
    IncidentFactory(project=project, status=IncidentStatus.stable)
    IncidentFactory(project=project, status=IncidentStatus.closed)

    result = get_open_incident_count(db_session=session, current_user=user)

    by_project = {r["project_id"]: r for r in result}
    assert project.id in by_project
    assert by_project[project.id]["count"] == 2


def test_get_open_incident_count_only_closed(session, project, user, organization):
    """The view function excludes projects with only closed incidents."""
    from dispatch.incident.views import get_open_incident_count
    from tests.factories import IncidentFactory

    project.organization = organization
    session.add(project)
    session.commit()

    IncidentFactory(project=project, status=IncidentStatus.closed)

    result = get_open_incident_count(db_session=session, current_user=user)
    project_ids = [r["project_id"] for r in result]
    assert project.id not in project_ids
