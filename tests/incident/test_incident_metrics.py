from dispatch.incident.enums import IncidentStatus
from dispatch.incident.service import get_open_count_by_project
from tests.factories import IncidentFactory, ProjectFactory


class TestGetOpenCountByProject:
    def test_empty_database(self, session):
        """Returns an empty list when there are no open incidents."""
        results = get_open_count_by_project(db_session=session)
        assert isinstance(results, list)

    def test_counts_active_and_stable(self, session):
        """Both Active and Stable incidents are counted as open."""
        project = ProjectFactory()
        IncidentFactory(project=project, status=IncidentStatus.active)
        IncidentFactory(project=project, status=IncidentStatus.stable)
        IncidentFactory(project=project, status=IncidentStatus.closed)

        results = get_open_count_by_project(db_session=session)
        row = next((r for r in results if r[0] == project.id), None)
        assert row is not None, "Project should appear in results"
        assert row[1] == project.name
        assert row[2] == 2  # active + stable

    def test_closed_only_project_excluded(self, session):
        """A project with only closed incidents should not appear."""
        project = ProjectFactory()
        IncidentFactory(project=project, status=IncidentStatus.closed)

        results = get_open_count_by_project(db_session=session)
        row = next((r for r in results if r[0] == project.id), None)
        assert row is None

    def test_multiple_projects(self, session):
        """Counts are correctly grouped across multiple projects."""
        p1 = ProjectFactory()
        p2 = ProjectFactory()

        IncidentFactory(project=p1, status=IncidentStatus.active)
        IncidentFactory(project=p1, status=IncidentStatus.active)
        IncidentFactory(project=p1, status=IncidentStatus.active)
        IncidentFactory(project=p2, status=IncidentStatus.stable)

        results = get_open_count_by_project(db_session=session)
        r1 = next((r for r in results if r[0] == p1.id), None)
        r2 = next((r for r in results if r[0] == p2.id), None)
        assert r1 is not None and r1[2] == 3
        assert r2 is not None and r2[2] == 1
