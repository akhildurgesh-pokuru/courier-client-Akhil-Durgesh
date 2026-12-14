
"""Tests for authenticated client configuration."""

import pytest
import responses

from datetime import date
from decimal import Decimal

import requests

from courier_client import Shipment, ShipmentRequest

from courier_client import FastShipClient


def test_default_headers() -> None:
    """Verify that required HTTP headers are configured."""

    client = FastShipClient(token="test-token")

    assert client.session.headers["Authorization"] == (
        "Bearer test-token"
    )
    assert client.session.headers["Accept"] == "application/json"
    assert client.session.headers["User-Agent"] == (
        "courier-client/0.1.0"
    )

    client.close()


def test_default_timeout() -> None:
    """Verify the default timeout values."""

    client = FastShipClient(token="test-token")

    assert client.timeout == (3.05, 10)

    client.close()


def test_custom_timeout() -> None:
    """Verify that timeout values can be customized."""

    client = FastShipClient(
        token="test-token",
        timeout=(2, 5),
    )

    assert client.timeout == (2, 5)

    client.close()


def test_token_from_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify that the token is loaded from the environment."""

    monkeypatch.setenv("FASTSHIP_TOKEN", "env-test-token")

    client = FastShipClient.from_env()

    assert client.session.headers["Authorization"] == (
        "Bearer env-test-token"
    )

    client.close()


def test_explicit_token_priority(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify that an explicit token takes priority."""

    monkeypatch.setenv("FASTSHIP_TOKEN", "env-token")

    client = FastShipClient(token="explicit-token")

    assert client.session.headers["Authorization"] == (
        "Bearer explicit-token"
    )

    client.close()


def test_missing_token(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify that a missing token raises an error."""

    monkeypatch.delenv("FASTSHIP_TOKEN", raising=False)

    with pytest.raises(
        ValueError,
        match="FASTSHIP_TOKEN is required",
    ):
        FastShipClient()


def test_token_masking() -> None:
    """Verify masking without modifying the actual token."""

    client = FastShipClient(token="test-secret-token")

    headers = client.safe_headers()

    assert headers["Authorization"] == "Bearer ********"

    assert client.session.headers["Authorization"] == (
        "Bearer test-secret-token"
    )

    client.close()


def test_base_url_from_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify custom base URL and trailing slash removal."""

    monkeypatch.setenv("FASTSHIP_TOKEN", "test-token")
    monkeypatch.setenv(
        "FASTSHIP_BASE_URL",
        "https://api.fastship.example/v1/",
    )

    client = FastShipClient.from_env()

    assert client.base_url == (
        "https://api.fastship.example/v1"
    )

    client.close()


@responses.activate
def test_authenticated_request() -> None:
    """Verify that requests include authentication and timeout."""

    url = "https://api.fastship.example/v1/shipments/FS001"

    responses.get(
        url,
        json={"awb": "FS001", "status": "CREATED"},
        status=200,
        match=[
            responses.matchers.header_matcher(
                {"Authorization": "Bearer test-token"}
            ),
            responses.matchers.request_kwargs_matcher(
                {"timeout": (3.05, 10)}
            ),
        ],
    )

    client = FastShipClient(token="test-token")

    response = client._request("GET", "/shipments/FS001")

    assert response.status_code == 200
    assert response.json()["awb"] == "FS001"
    assert len(responses.calls) == 1

    client.close()



def make_shipment_request() -> ShipmentRequest:
    """Create sample shipment data for tests."""

    return ShipmentRequest(
        order_id="ORD-1001",
        consignee="Asha",
        phone="9876543210",
        pincode="600001",
        weight_g=750,
        cod_amount=Decimal("499.00"),
    )


def test_shipment_serialization() -> None:
    request = make_shipment_request()

    data = request.to_dict()

    assert data == {
        "order_id": "ORD-1001",
        "consignee": "Asha",
        "phone": "9876543210",
        "pincode": "600001",
        "weight_g": 750,
        "cod_amount": "499.00",
    }


def test_shipment_deserialization() -> None:
    shipment = Shipment.from_dict(
        {
            "awb": "FS123456789",
            "status": "CREATED",
            "eta": "2026-11-26",
        }
    )

    assert shipment.awb == "FS123456789"
    assert shipment.status == "CREATED"
    assert shipment.eta == date(2026, 11, 26)


@responses.activate
def test_create_shipment_success() -> None:
    request = make_shipment_request()

    responses.post(
        "https://api.fastship.example/v1/shipments",
        json={
            "awb": "FS123456789",
            "status": "CREATED",
            "eta": "2026-11-26",
        },
        status=201,
        match=[
            responses.matchers.json_params_matcher(
                request.to_dict()
            ),
            responses.matchers.header_matcher(
                {
                    "Authorization": "Bearer test-token",
                    "Content-Type": "application/json",
                    "Idempotency-Key": "ORD-1001-v1",
                }
            ),
        ],
    )

    client = FastShipClient(token="test-token")

    try:
        shipment = client.create_shipment(
            request,
            "ORD-1001-v1",
        )

        assert isinstance(shipment, Shipment)
        assert shipment.awb == "FS123456789"
        assert shipment.status == "CREATED"
        assert shipment.eta == date(2026, 11, 26)
        assert len(responses.calls) == 1

    finally:
        client.close()


def test_empty_idempotency_key() -> None:
    client = FastShipClient(token="test-token")

    try:
        with pytest.raises(
            ValueError,
            match="Idempotency key is Required",
        ):
            client.create_shipment(
                make_shipment_request(),
                "",
            )

    finally:
        client.close()


@responses.activate
def test_create_shipment_unexpected_status() -> None:
    responses.post(
        "https://api.fastship.example/v1/shipments",
        status=200,
        json={},
    )

    client = FastShipClient(token="test-token")

    try:
        with pytest.raises(
            ValueError,
            match="Expected status 201",
        ):
            client.create_shipment(
                make_shipment_request(),
                "ORD-1001-v1",
            )

    finally:
        client.close()


@responses.activate
def test_create_shipment_bad_request() -> None:
    responses.post(
        "https://api.fastship.example/v1/shipments",
        status=400,
        json={
            "error": {
                "code": "BAD_REQUEST",
                "message": "Invalid shipment data",
            }
        },
    )

    client = FastShipClient(token="test-token")

    try:
        with pytest.raises(requests.HTTPError):
            client.create_shipment(
                make_shipment_request(),
                "ORD-1001-v1",
            )

    finally:
        client.close()

