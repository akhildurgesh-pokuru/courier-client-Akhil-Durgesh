# courier-client-Akhil-Durgesh
# Courier Partner Integration Client

A reusable Python client for FastShip courier APIs.

## Installation

python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

## M01: Explore HTTP with plain requests

- HTTP status codes
- GET and POST requests
- Custom headers
- JSON request and response bodies
- Request timeouts

### Run

python examples/explore_http.py

### Tests and quality checks

pytest -v
ruff check .
black --check .
mypy src



## M02: Authenticated Session Client

### Objective

Implement a reusable FastShipClient using requests.Session with authentication, default headers, environment-based configuration and request timeouts.

### Features

- Reusable HTTP session and connection pooling.
- Bearer token authentication.
- Default Accept and User-Agent headers.
- Connection timeout of 3.05 seconds.
- Read timeout of 10 seconds.
- Environment variable configuration.
- Safe masking of authentication tokens.
- Offline automated tests.

### Configuration

Set the environment variables:

```bash
export FASTSHIP_TOKEN="demo-token-123"
export FASTSHIP_BASE_URL="https://api.fastship.example/v1"
```

### Usage

```python
from courier_client import FastShipClient

client = FastShipClient.from_env()

headers = client.safe_headers()

print(headers["User-Agent"])
print(headers["Authorization"])

client.close()
```

### Run the example

```bash
python examples/authenticated_session.py
```

### Expected Output

```text
Base URL: https://api.fastship.example/v1
Timeout: (3.05, 10)
courier-client/0.1.0
Bearer ********
```

### Run Tests

```bash
pytest tests/test_client.py -v
```

### Code Quality

```bash
ruff check .
black --check .
mypy src
pytest -v
```

FastShip is a fictional API defined by the project workbook. HTTP requests are mocked in automated tests, so no real courier credentials or internet connection are required.


## M03: Create a Shipment

### Objective

Implement shipment booking using HTTP POST requests, dataclasses, JSON serialization, response deserialization and idempotency keys.

### Features

- ShipmentRequest and Shipment dataclasses.
- POST /v1/shipments endpoint integration.
- Decimal handling for cash on delivery amounts.
- JSON request serialization.
- Response deserialization into Python objects.
- Idempotency-Key header to support safe shipment booking.
- HTTP 201 status verification.
- Offline unit tests using responses.

### Run the example

```bash
export FASTSHIP_TOKEN="demo-token-123"
export FASTSHIP_BASE_URL="https://api.fastship.example/v1"

python examples/create_shipment.py
```

### Expected Output

```text
Shipment booked successfully!
Shipment(awb='FS123456789', status='CREATED', eta=datetime.date(2026, 11, 26))
```

### Run Tests

```bash
python -m pytest tests/test_client.py -v
```

### Quality Checks

```bash
python -m ruff check .
python -m black --check .
python -m mypy src
python -m pytest -v
```

The FastShip API is fictional. The example and automated tests use mocked HTTP responses without contacting a real server.