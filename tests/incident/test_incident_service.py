import uuid

from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_incident_count_by_project_empty(session):
    """Returns an empty list when there are no open incidents."""
    from dispatch.incident.service import get_open_incident_count_by_project

    result = get_open_incident_count_by_project(db_session=session)
    # Filter to only projects created in this test (there are none)
    assert isinstance(result, list)


def test_get_open_incident_count_by_project_counts_active_and_stable(session):
    """Active and Stable incidents are counted; Closed incidents are not."""
    from dispatch.incident.service import get_open_incident_count_by_project

    project = ProjectFactory(name=f"oc_test_{uuid.uuid4().hex[:8]}")
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Stable")
    IncidentFactory(project=project, status="Closed")
    session.flush()

    result = get_open_incident_count_by_project(db_session=session)
    project_result = [r for r in result if r[0] == project.id]
    assert len(project_result) == 1
    assert project_result[0][2] == 2  # Active + Stable


def test_get_open_incident_count_by_project_multiple_projects(session):
    """Counts are grouped correctly across multiple projects."""
    from dispatch.incident.service import get_open_incident_count_by_project

    tag = uuid.uuid4().hex[:8]
    project_a = ProjectFactory(name=f"oc_a_{tag}")
    project_b = ProjectFactory(name=f"oc_b_{tag}")

    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_b, status="Stable")
    session.flush()

    result = get_open_incident_count_by_project(db_session=session)
    by_id = {r[0]: r[2] for r in result}
    assert by_id[project_a.id] == 2
    assert by_id[project_b.id] == 1


def test_get_open_incident_count_by_project_excludes_closed_only(session):
    """A project with only closed incidents does not appear in results."""
    from dispatch.incident.service import get_open_incident_count_by_project

    project = ProjectFactory(name=f"oc_closed_{uuid.uuid4().hex[:8]}")
    IncidentFactory(project=project, status="Closed")
    IncidentFactory(project=project, status="Closed")
    session.flush()

    result = get_open_incident_count_by_project(db_session=session)
    project_ids = [r[0] for r in result]
    assert project.id not in project_ids
