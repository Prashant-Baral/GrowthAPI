
def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"health": "all good"}


def test_root_endpoint(client):
    response = client.get("/root")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to GrowthAPI",
        "status": "running",
    }
