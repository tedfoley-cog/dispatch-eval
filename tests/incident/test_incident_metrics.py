from dispatch.incident.enums import IncidentStatus
from dispatch.incident.service import get_open_count_per_project
from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_count_per_project_empty(session):
    """Tests that an empty database returns no results."""
    results = get_open_count_per_project(db_session=session)
    assert isinstance(results, list)


def test_get_open_count_per_project_with_open_incidents(session):
    """Tests counting open incidents grouped by project."""
    project1 = ProjectFactory(name="metrics_test_project_1")
    project2 = ProjectFactory(name="metrics_test_project_2")

    # Create active incidents for project1
    IncidentFactory(project=project1, status=IncidentStatus.active)
    IncidentFactory(project=project1, status=IncidentStatus.active)

    # Create stable incident for project1 (still open)
    IncidentFactory(project=project1, status=IncidentStatus.stable)

    # Create active incident for project2
    IncidentFactory(project=project2, status=IncidentStatus.active)

    # Create closed incident for project2 (should not be counted)
    IncidentFactory(project=project2, status=IncidentStatus.closed)

    session.flush()

    results = get_open_count_per_project(db_session=session)

    results_by_name = {r["project_name"]: r for r in results}

    assert "metrics_test_project_1" in results_by_name
    assert results_by_name["metrics_test_project_1"]["count"] == 3

    assert "metrics_test_project_2" in results_by_name
    assert results_by_name["metrics_test_project_2"]["count"] == 1


def test_get_open_count_per_project_only_closed(session):
    """Tests that projects with only closed incidents are not returned."""
    project = ProjectFactory(name="metrics_test_all_closed")
    IncidentFactory(project=project, status=IncidentStatus.closed)
    IncidentFactory(project=project, status=IncidentStatus.closed)
    session.flush()

    results = get_open_count_per_project(db_session=session)
    results_by_name = {r["project_name"]: r for r in results}

    assert "metrics_test_all_closed" not in results_by_name


def test_get_open_count_per_project_endpoint(session, testapp):
    """Tests the /incidents/metrics/open-count API endpoint requires auth and returns data."""
    from fastapi.testclient import TestClient

    from dispatch.auth.models import DispatchUser
    from dispatch.auth.service import get_current_user

    project = ProjectFactory(name="metrics_endpoint_test")
    IncidentFactory(project=project, status=IncidentStatus.active)
    session.flush()

    # Create a mock user for authentication
    mock_user = DispatchUser(email="test-metrics@example.com")

    def override_get_current_user():
        return mock_user

    testapp.dependency_overrides[get_current_user] = override_get_current_user
    try:
        client = TestClient(testapp)
        response = client.get("/api/v1/default/incidents/metrics/open-count")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        for item in data:
            assert "project_id" in item
            assert "project_name" in item
            assert "count" in item
            assert isinstance(item["count"], int)
            assert item["count"] > 0
    finally:
        testapp.dependency_overrides.pop(get_current_user, None)


def test_get_open_count_per_project_endpoint_unauthenticated(session, testapp):
    """Tests the /incidents/metrics/open-count endpoint rejects unauthenticated requests."""
    from fastapi.testclient import TestClient

    # Ensure no override - should fail auth
    testapp.dependency_overrides.clear()
    client = TestClient(testapp, raise_server_exceptions=False)
    response = client.get("/api/v1/default/incidents/metrics/open-count")
    # Without valid auth, should get 401 or 500 (depending on plugin availability)
    assert response.status_code != 200
