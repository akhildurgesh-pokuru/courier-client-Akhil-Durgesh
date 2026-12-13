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