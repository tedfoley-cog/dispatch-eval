import random
import uuid

import pytest

from dispatch.enums import Visibility
from dispatch.incident.enums import IncidentStatus
from dispatch.incident.models import Incident
from dispatch.incident.service import get_open_count_by_project
from dispatch.project.models import Project


@pytest.fixture
def session(db):
    """Override the session fixture to ensure clean state for these tests."""
    from tests.database import Session

    session = Session()
    session.begin_nested()
    session.expire_all()

    try:
        yield session
    finally:
        try:
            session.rollback()
        except Exception:
            session.close()
        finally:
            Session.remove()


def _make_project(session, *, suffix=""):
    """Create a uniquely-named project inside the current transaction."""
    uid = uuid.uuid4().hex[:8]
    project = Project(
        id=random.randint(500_000, 999_999),
        name=f"test_project_{uid}{suffix}",
        default=False,
    )
    session.add(project)
    session.flush()
    return project


def _make_incident(session, project, status):
    """Create a minimal incident inside the current transaction."""
    uid = uuid.uuid4().hex[:8]
    incident = Incident(
        id=random.randint(500_000, 999_999),
        title=f"incident_{uid}",
        description="test",
        status=status,
        visibility=Visibility.open,
        project_id=project.id,
    )
    session.add(incident)
    session.flush()
    return incident


def _count_for_project(results, project_id):
    """Return the open-incident count for a given project, or 0 if absent."""
    for r in results:
        if r["project_id"] == project_id:
            return r["count"]
    return 0


def test_open_count_excludes_closed(session):
    """A project with only closed incidents does not appear in the results."""
    project = _make_project(session)
    _make_incident(session, project, IncidentStatus.closed)

    results = get_open_count_by_project(db_session=session)

    assert _count_for_project(results, project.id) == 0


def test_open_count_single_project(session):
    """Counts active and stable incidents as open for one project."""
    project = _make_project(session)

    _make_incident(session, project, IncidentStatus.active)
    _make_incident(session, project, IncidentStatus.stable)
    _make_incident(session, project, IncidentStatus.closed)

    results = get_open_count_by_project(db_session=session)

    row = next(r for r in results if r["project_id"] == project.id)
    assert row["project_name"] == project.name
    assert row["count"] == 2  # active + stable, not closed


def test_open_count_multiple_projects(session):
    """Returns separate counts for each project."""
    proj_a = _make_project(session, suffix="_a")
    proj_b = _make_project(session, suffix="_b")

    _make_incident(session, proj_a, IncidentStatus.active)
    _make_incident(session, proj_a, IncidentStatus.active)
    _make_incident(session, proj_a, IncidentStatus.active)
    _make_incident(session, proj_b, IncidentStatus.stable)

    results = get_open_count_by_project(db_session=session)

    assert _count_for_project(results, proj_a.id) == 3
    assert _count_for_project(results, proj_b.id) == 1


def test_open_count_no_incidents(session):
    """Project with zero incidents does not appear in results."""
    project = _make_project(session)

    results = get_open_count_by_project(db_session=session)

    assert _count_for_project(results, project.id) == 0
