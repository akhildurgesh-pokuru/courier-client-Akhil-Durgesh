import requests
import responses


@responses.activate
def test_http_status() -> None:
    responses.get(
        "https://httpbin.org/status/404",
        status=404,
    )

    response = requests.get(
        "https://httpbin.org/status/404",
        timeout=5,
    )

    assert response.status_code == 404
    assert response.ok is False