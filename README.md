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


## M04: Track a Shipment (GET and JSON Parsing)

### Objective

Implement shipment tracking functionality using the HTTP GET method and convert nested JSON responses into Python objects.

### Concepts Covered

- HTTP GET requests
- Path parameters
- Nested JSON deserialization
- Dataclasses and object composition
- Datetime conversion
- Class methods and computed properties
- Custom exceptions and inheritance
- HTTP status code handling
- Mock API responses
- Automated unit testing

### Implementation

- Created the `TrackingEvent` dataclass to represent individual shipment events, including timestamp, location and note.
- Created the `Tracking` dataclass to store the AWB number, shipment status and list of tracking events.
- Implemented `from_dict()` methods to convert dictionaries into Python objects.
- Used `datetime.fromisoformat()` to convert timestamp strings into datetime objects.
- Implemented the `last_event` property to identify the latest tracking event based on timestamps.
- Implemented the `track(awb)` method inside `FastShipClient` using the existing authenticated session.
- Created `CourierError` and `ShipmentNotFound` custom exceptions.
- Handled HTTP 200 and 404 responses.
- Used the `responses` library to simulate successful and unsuccessful tracking requests.

### API Endpoint

| Method | Endpoint | Description |
|---|---|---|
| GET | `/shipments/{awb}` | Retrieve shipment tracking information |

### HTTP Status Codes

| Status Code | Description |
|---|---|
| 200 | Tracking information retrieved successfully |
| 401 | Authentication failed |
| 404 | Shipment not found |
| 503 | Service unavailable |

### Execution Flow

1. The application calls `client.track(awb)` with the shipment's AWB number.
2. The client constructs the endpoint using the AWB number.
3. The `_request()` method sends an authenticated GET request.
4. The mocked API returns an HTTP response containing shipment details and tracking events.
5. The `response.json()` method converts the JSON response into a Python dictionary.
6. The `TrackingEvent.from_dict()` method converts each event dictionary into a TrackingEvent object.
7. The `Tracking.from_dict()` method constructs the final Tracking object.
8. The `last_event` property identifies the latest event using its timestamp.
9. The tracking object is returned to the application.
10. If the shipment does not exist, the client raises `ShipmentNotFound`.

### Sample Input

```python
tracking = client.track("FS123456789")

print(tracking.awb)
print(tracking.status)
print(tracking.last_event)
```

### Sample Server Response

```json
{
    "awb": "FS123456789",
    "status": "IN_TRANSIT",
    "events": [
        {
            "ts": "2026-11-22T09:30:00Z",
            "location": "Chennai Hub",
            "note": "Picked up"
        },
        {
            "ts": "2026-11-22T18:10:00Z",
            "location": "Bengaluru Hub",
            "note": "Arrived"
        }
    ]
}
```

### Expected Output

```text
Shipment tracked successfully!
AWB: FS123456789
Status: IN_TRANSIT
Latest event: Arrived at Bengaluru Hub

Tracking history:
2026-11-22 09:30:00+00:00 Chennai Hub Picked up
2026-11-22 18:10:00+00:00 Bengaluru Hub Arrived

Tracking unknown shipment:
ShipmentNotFound: AWB FS000000000 not found
```

### Files Modified

| File | Description |
|---|---|
| `src/courier_client/models.py` | Tracking and TrackingEvent dataclasses |
| `src/courier_client/client.py` | Shipment tracking functionality |
| `src/courier_client/errors.py` | Custom exception classes |
| `src/courier_client/__init__.py` | Package exports |
| `examples/track_shipment.py` | Practical tracking demonstration |
| `tests/test_client.py` | Automated tracking tests |

### Run the Example

```bash
export FASTSHIP_TOKEN="demo-token-123"
export FASTSHIP_BASE_URL="https://api.fastship.example/v1"

python examples/track_shipment.py
```

### Run Unit Tests

```bash
python -m pytest tests/test_client.py -v -k "track"
```

### Test Cases Covered

- Successful shipment tracking
- Unknown shipment exception handling
- Tracking event deserialization
- Empty tracking history
- Latest event identification from unordered events
- Unexpected HTTP status codes
- Server error handling

### Quality Checks

```bash
python -m ruff check .
python -m black --check .
python -m mypy src
python -m pytest -v
```

### Learning Outcomes

Through this milestone, we learned how to retrieve information from an external API using GET requests, convert nested JSON responses into structured Python objects, process timestamps, identify the latest tracking event and handle missing resources using custom exceptions. We also understood the separation between the calling application, client library and mocked server responses.

All tracking operations are demonstrated using mocked HTTP responses without requiring an actual courier server or database.

### Industry Practice Learned

Convert raw API responses into typed business objects so that applications can access structured data without directly handling nested JSON dictionaries.

## M05: Update and Cancel Shipments

### Objective

Implement delivery address updates using HTTP PUT and shipment cancellation using HTTP DELETE.

### Implementation

- Added an Address dataclass for representing delivery addresses.
- Implemented address serialization using to_dict().
- Implemented update_address() using HTTP PUT.
- Implemented cancel() using HTTP DELETE.
- Handled HTTP 204 responses without JSON parsing.
- Added ConflictError and CancellationNotAllowed exceptions.
- Reused ShipmentNotFound for unknown shipments.
- Implemented safe extraction of server error messages.
- Added offline automated tests using responses.

### API Endpoints

| Method | Endpoint | Success |
|---|---|---|
| PUT | /shipments/{awb}/address | 200 |
| DELETE | /shipments/{awb} | 204 |

The workbook does not specify the address schema or successful PUT response body. This implementation assumes line1, city and pincode fields and a Shipment response.

### Run the Examples

```bash
export FASTSHIP_TOKEN="demo-token-123"
export FASTSHIP_BASE_URL="https://api.fastship.example/v1"

python examples/update_shipment.py
python examples/cancel_shipment.py
```

### Expected Cancellation Output

```text
Cancellation result: True
CancellationNotAllowed: Shipment already picked up
```

### Run Tests

```bash
python -m pytest tests/test_client.py -v -k "update_address or cancel or address_serialization"
```

### Quality Checks

```bash
python -m ruff check .
python -m black --check .
python -m mypy src
python -m pytest -v
```

The examples use mocked HTTP responses and do not modify any actual courier database.

## M06: Status Codes to Exceptions

### Objective

Centralize HTTP response checking and network exception handling inside the common _request() method.

### Implementation

- Expanded the CourierError exception hierarchy.
- Mapped HTTP status codes to meaningful custom exceptions.
- Implemented safe extraction of structured server error responses.
- Added field-level messages to ValidationFailed.
- Added Retry-After header handling to RateLimited.
- Translated requests timeout and connection exceptions into courier exceptions.
- Handled invalid JSON responses safely.
- Refactored create_shipment(), track(), update_address() and cancel().
- Updated previous milestone tests to use the new exception hierarchy.
- Added parameterized offline tests for HTTP and network failures.

### Exception Mapping

| Status or failure | Exception |
|---|---|
| 400 | BadRequest |
| 401, 403 | AuthenticationError |
| 404 | ShipmentNotFound |
| 409 | ConflictError / CancellationNotAllowed |
| 422 | ValidationFailed |
| 429 | RateLimited |
| 5xx | ServerError |
| Timeout | UpstreamTimeout |
| Connection error | UpstreamUnavailable |
| Invalid successful response | UnexpectedResponse |

### Run Example

```bash
export FASTSHIP_TOKEN="demo-token-123"
export FASTSHIP_BASE_URL="https://api.fastship.example/v1"

python examples/error_handling.py
```

### Run Tests

```bash
python -m pytest tests/test_errors.py -v
python -m pytest -v
```

### Quality Checks

```bash
python -m ruff check .
python -m black --check .
python -m mypy src
```

The error-handling demonstrations use mocked responses and do not require a real courier API.

Numeric Retry-After values are stored in seconds. Automatic retries and exponential backoff will be implemented in M07.