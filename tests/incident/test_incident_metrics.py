from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_incident_count(session, testapp):
    """Test the /incidents/metrics/open-count endpoint returns correct counts."""
    from fastapi.testclient import TestClient
    from dispatch.auth.service import get_current_user
    from dispatch.auth.models import DispatchUser

    project_a = ProjectFactory(name="metrics-project-a")
    project_b = ProjectFactory(name="metrics-project-b")

    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_a, status="Stable")
    IncidentFactory(project=project_a, status="Closed")
    IncidentFactory(project=project_b, status="Active")

    # Override auth dependency to bypass plugin lookup
    user = session.query(DispatchUser).first()
    if not user:
        from tests.factories import DispatchUserFactory

        user = DispatchUserFactory()

    testapp.dependency_overrides[get_current_user] = lambda: user
    try:
        client = TestClient(testapp)
        response = client.get("/api/v1/default/incidents/metrics/open-count")
        assert response.status_code == 200

        data = response.json()
        results_dict = {item["project_name"]: item["count"] for item in data}

        assert results_dict["metrics-project-a"] == 2
        assert results_dict["metrics-project-b"] == 1
    finally:
        testapp.dependency_overrides.pop(get_current_user, None)


def test_get_open_incident_count_no_incidents(session, testapp):
    """Test the endpoint returns empty list when no open incidents exist."""
    from fastapi.testclient import TestClient
    from dispatch.auth.service import get_current_user
    from dispatch.auth.models import DispatchUser

    project = ProjectFactory(name="metrics-empty-project")
    IncidentFactory(project=project, status="Closed")

    user = session.query(DispatchUser).first()
    if not user:
        from tests.factories import DispatchUserFactory

        user = DispatchUserFactory()

    testapp.dependency_overrides[get_current_user] = lambda: user
    try:
        client = TestClient(testapp)
        response = client.get("/api/v1/default/incidents/metrics/open-count")
        assert response.status_code == 200

        data = response.json()
        project_names = [item["project_name"] for item in data]
        assert "metrics-empty-project" not in project_names
    finally:
        testapp.dependency_overrides.pop(get_current_user, None)


def test_get_open_incident_count_unauthenticated(session, testapp):
    """Test that the endpoint requires authentication (no override)."""
    from fastapi.testclient import TestClient

    # Ensure no auth override - request should fail
    testapp.dependency_overrides.pop(
        __import__("dispatch.auth.service", fromlist=["get_current_user"]).get_current_user, None
    )
    client = TestClient(testapp)
    response = client.get("/api/v1/default/incidents/metrics/open-count")
    # Without auth plugin registered, request should fail
    assert response.status_code != 200
