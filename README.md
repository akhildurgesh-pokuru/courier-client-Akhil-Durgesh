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


## M07: Timeouts and Retries with Exponential Backoff

### Objective

Implement a resilient HTTP retry mechanism that automatically recovers from temporary network failures and retryable HTTP errors while preventing unsafe duplicate requests.

### Concepts Covered

- HTTP retries
- Connection and read timeouts
- Exponential backoff
- Random jitter
- Idempotent HTTP operations
- Idempotency-Key header
- Retry-After header
- Dependency injection
- Callable functions
- Immutable dataclasses
- Exception propagation
- Parameterized testing
- Pytest fixtures

### Implementation

- Created retry.py containing the RetryPolicy dataclass.
- Implemented a maximum of three request attempts.
- Implemented exponential backoff with delays of 0.5 and 1.0 seconds.
- Added random positive jitter of up to 20%.
- Implemented retry eligibility based on HTTP methods and status codes.
- Allowed POST retries only when a non-empty Idempotency-Key is present.
- Implemented Retry-After header handling.
- Injected the sleep function to support fast offline testing.
- Integrated the retry loop into FastShipClient._request().
- Reused the centralized M06 exception handling after retry exhaustion.
- Added retry-related automated tests and updated previous error tests.

### Retry Policy

| Parameter | Value |
|---|---|
| Maximum attempts | 3 |
| Maximum retries | 2 |
| Base delay | 0.5 seconds |
| Backoff multiplier | 2 |
| Maximum jitter | 20% |
| Retryable HTTP status codes | 429, 502, 503, 504 |
| Retryable network failures | Timeout, ConnectionError |

HTTP 500 is mapped to ServerError but is not retried under the explicit M07 retry requirements.

### HTTP Method Rules

| Method | Retry Allowed |
|---|---|
| GET | Yes |
| PUT | Yes |
| DELETE | Yes |
| POST with Idempotency-Key | Yes |
| POST without Idempotency-Key | No |

### Execution Flow

1. The application calls a public shipment method.
2. The method invokes the common _request() method.
3. The retry policy determines whether the HTTP method can be retried.
4. The authenticated session sends an HTTP request.
5. Temporary failures are checked against the retry policy.
6. The client calculates the exponential backoff delay and jitter.
7. The Retry-After header is respected when available.
8. The injected sleep function applies or simulates the waiting period.
9. The client repeats eligible requests until success or attempt exhaustion.
10. Final failures are translated into M06 custom exceptions.

### Run Example

```bash
export FASTSHIP_TOKEN="demo-token-123"
export FASTSHIP_BASE_URL="https://api.fastship.example/v1"

python examples/retry_shipment.py
```

### Expected Output

```text
attempt 1 GET /shipments/FS123456789 -> 503
waiting 0.50s before retry
Simulated sleep: 0.50s
attempt 2 GET /shipments/FS123456789 -> 503
waiting 1.00s before retry
Simulated sleep: 1.00s
attempt 3 GET /shipments/FS123456789 -> 200

Shipment tracked successfully!
AWB: FS123456789
Status: IN_TRANSIT
Latest event: Arrived at Bengaluru Hub
Total HTTP attempts: 3
```

### Run Unit Tests

```bash
python -m pytest tests/test_retry.py -v
python -m pytest -v
```

### Quality Checks

```bash
python -m ruff check .
python -m black --check .
python -m mypy src
```

### Learning Outcomes

Through this milestone, we learned how to build a resilient API client using controlled retries, exponential backoff, jitter and idempotency. We also learned how dependency injection makes timing-related functionality easier to test without real delays.

### Industry Practice Learned

Retries with exponential backoff and jitter prevent temporarily overloaded services from receiving repeated bursts of requests. Idempotency determines which operations can be safely repeated.

All demonstrations and automated tests use mocked HTTP responses without requiring an actual courier API.


## M08: Pagination Iterator

### Objective

Implement lazy shipment pagination using Python generators, allowing applications to retrieve and process large collections of shipments without loading the entire dataset into memory.

### Concepts Covered

- HTTP GET query parameters
- URL encoding
- Pagination
- Status-based filtering
- Python iterators and generators
- yield and next()
- Lazy evaluation
- StopIteration
- Nested JSON deserialization
- Pytest generator fixtures
- Query parameter matching
- Memory-efficient data processing

### Implementation

- Extended the existing _request() method to support query parameters.
- Implemented iter_shipments(status=None, page_size=100).
- Used Python generators to return Shipment objects individually.
- Followed the next_page value returned by the server.
- Terminated pagination when next_page became None.
- Reused Shipment.from_dict() for response deserialization.
- Added validation for page size, shipment items and pagination metadata.
- Reused M06 centralized exception handling.
- Reused M07 automatic retries for temporary failures during pagination.
- Implemented offline pagination tests using mocked HTTP responses.

### API Endpoint

| Method | Endpoint | Success Status |
|---|---|---|
| GET | /shipments?status=&page=&page_size= | 200 |

### Query Parameters

| Parameter | Description | Default |
|---|---|---|
| status | Filter shipments by status | None |
| page | Page number requested from the server | 1 |
| page_size | Maximum records requested per page | 100 |

### Execution Flow

1. The application calls iter_shipments().
2. A generator object is created without sending an HTTP request.
3. Iterating over the generator triggers the first page request.
4. Query parameters are encoded into the request URL.
5. The server returns a list of shipments and next_page.
6. The client converts the JSON response into a Python dictionary.
7. Each shipment dictionary is converted into a Shipment object.
8. The generator yields shipments individually.
9. Once the current page is consumed, the client requests next_page.
10. Pagination terminates when next_page is None.

### Sample Usage

```python
for shipment in client.iter_shipments(
    status="IN_TRANSIT",
    page_size=2,
):
    print(shipment.awb)
```

### Expected Output

```text
FS1
FS2
FS3
```

### Run Example

```bash
export FASTSHIP_TOKEN="demo-token-123"
export FASTSHIP_BASE_URL="https://api.fastship.example/v1"

python examples/list_shipments.py
```

### Run Unit Tests

```bash
python -m pytest tests/test_pagination.py -v
python -m pytest -v
```

### Quality Checks

```bash
python -m ruff check .
python -m black --check .
python -m mypy src
```

### Learning Outcomes

Through this milestone, we learned how to retrieve large datasets through paginated API requests and process records lazily using Python generators. We also understood how query parameters control server-side filtering and pagination, how generator execution pauses and resumes, and how existing retry and error-handling mechanisms can be reused.

### Industry Practice Learned

Lazy pagination allows applications to process large datasets using page-bounded memory, provided the caller does not accumulate all returned objects.

All demonstrations and automated tests use mocked HTTP responses without requiring an actual courier server or database.


## M09: Command Line Interface and Logging

### Objective

Provide a command-line interface for shipment operations and implement safe HTTP request logging for monitoring and debugging.

### Concepts Covered

- Command Line Interface (CLI)
- Command-line arguments
- argparse
- Positional and optional arguments
- Subparsers
- Namespace objects
- Exit codes
- Standard output and standard error
- Python logging
- Logging levels
- Request IDs and UUID
- HTTP request duration measurement
- Sensitive information protection
- Console script entry points
- Pytest capsys, caplog and monkeypatch fixtures

### Implementation

- Created cli.py using Python's argparse module.
- Implemented track, cancel and list commands.
- Connected CLI commands to existing FastShipClient methods.
- Implemented argument validation and automatic help messages.
- Implemented exit codes for successful execution, courier errors and invalid command usage.
- Reused M08 lazy pagination for shipment listing.
- Added request ID generation using UUID4.
- Added X-Request-ID headers to outgoing requests.
- Preserved request IDs across retry attempts.
- Implemented request duration measurement using time.perf_counter().
- Logged HTTP method, path, status, duration, request ID and attempt number.
- Avoided logging authentication headers and full phone numbers.
- Registered the courier console script in pyproject.toml.
- Added offline CLI demonstrations and automated tests.

### CLI Commands

| Command | Description |
|---|---|
| courier track AWB | Retrieve shipment tracking information |
| courier cancel AWB | Cancel an existing shipment |
| courier list | Retrieve all shipments |
| courier list --status IN_TRANSIT | Retrieve shipments matching the given status |
| courier list --page-size 20 | Retrieve shipments using a custom page size |
| courier --help | Display available CLI commands |

### Exit Codes

| Exit Code | Description |
|---|---|
| 0 | Successful execution |
| 1 | Courier operation or configuration failure |
| 2 | Invalid command usage |

### Request Logging

Each HTTP request attempt records the following information:

- HTTP method
- Request path
- HTTP status or network failure category
- Request duration in milliseconds
- Unique request ID
- Retry attempt number

Authentication headers and request bodies are not written to request logs.

### Installation

```bash
python -m pip install -e ".[dev]"
```

### Configure Environment Variables

```bash
export FASTSHIP_TOKEN="demo-token"
export FASTSHIP_BASE_URL="https://api.fastship.example/v1"
```

### Available Commands

```bash
courier --help

courier track FS123456789

courier cancel FS123456789

courier list --status IN_TRANSIT

courier list --status IN_TRANSIT --page-size 2
```

Successful execution of shipment commands requires a reachable API. The default FastShip URL is fictional and is used for mocked demonstrations.

### Run the Mocked CLI Demonstration

```bash
python examples/cli_demo.py
```

### Sample Tracking Output

```text
FS123456789 IN_TRANSIT Arrived at Bengaluru Hub (2026-11-22 18:10 UTC)
```

### Sample Error Output

```text
Error: AWB FS000000000 not found
```

### Sample Log

```text
INFO method=GET path=/shipments/FS123456789 status=200 duration_ms=125.40 request_id=4c162e4c-3f56-44c8-bc1a-1e4b362b3abc attempt=1
```

Request IDs and measured durations vary between executions.

### Files Modified

| File | Description |
|---|---|
| src/courier_client/cli.py | Command-line interface |
| src/courier_client/client.py | Request logging and request IDs |
| pyproject.toml | Courier console script registration |
| examples/cli_demo.py | Offline CLI demonstration |
| tests/test_cli.py | CLI tests |
| tests/test_client.py | Request logging and sensitive-data tests |

### Run Unit Tests

```bash
python -m pytest tests/test_cli.py -v

python -m pytest tests/test_client.py -v -k "logging or logs_hide or request_id_preserved"

python -m pytest -v
```

### Quality Checks

```bash
python -m ruff check .
python -m black --check .
python -m mypy src
```

### Learning Outcomes

Through this milestone, we learned how to expose a reusable Python client library through a command-line interface, process terminal arguments, validate user input, handle exit codes and record diagnostic information safely. We also understood how request IDs connect related HTTP attempts and how logging helps identify failures without exposing sensitive credentials.

### Industry Practice Learned

Operations teams benefit from simple command-line tools that provide meaningful output, predictable exit codes and safe diagnostic logs for troubleshooting.

All automated tests and offline CLI demonstrations use mocked HTTP responses.

##M10: Implementation of Testing Functionality