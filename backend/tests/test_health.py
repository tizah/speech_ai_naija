def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_languages_endpoint(client):
    response = client.get("/api/languages")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 5
    codes = {lang["code"] for lang in data}
    assert codes == {"ha", "yo", "ig", "ff", "en"}
