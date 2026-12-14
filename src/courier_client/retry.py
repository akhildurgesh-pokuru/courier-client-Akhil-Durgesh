
"""Retry rules and exponential backoff calculations."""

import random
from dataclasses import dataclass


RETRYABLE_STATUS_CODES = frozenset(
    {429, 502, 503, 504}
)

RETRYABLE_METHODS = frozenset(
    {"GET", "PUT", "DELETE"}
)


@dataclass(frozen=True)
class RetryPolicy:
    """Configuration and rules for retrying HTTP requests."""

    max_attempts: int = 3
    base_delay: float = 0.5
    jitter_ratio: float = 0.20

    def __post_init__(self) -> None:
        """Validate the retry configuration."""

        if not 1 <= self.max_attempts <= 3:
            raise ValueError(
                "max_attempts must be between 1 and 3"
            )

        if self.base_delay < 0:
            raise ValueError(
                "base_delay cannot be negative"
            )

        if not 0 <= self.jitter_ratio <= 0.20:
            raise ValueError(
                "jitter_ratio must be between 0 and 0.20"
            )

    def can_retry_method(
        self,
        method: str,
        headers: dict[str, str] | None = None,
    ) -> bool:
        """Determine whether an HTTP method is safe to retry."""

        method = method.upper()

        if method in RETRYABLE_METHODS:
            return True

        if method == "POST":
            return any(
                key.lower() == "idempotency-key"
                and bool(value.strip())
                for key, value in (headers or {}).items()
            )

        return False

    def is_retryable_status(
        self,
        status_code: int,
    ) -> bool:
        """Check whether an HTTP status permits retrying."""

        return status_code in RETRYABLE_STATUS_CODES

    def calculate_delay(
        self,
        attempt: int,
        retry_after: int | None = None,
    ) -> float:
        """Calculate the waiting time before the next attempt."""

        delay = self.base_delay * (
            2 ** (attempt - 1)
        )

        jitter = random.uniform(
            0,
            delay * self.jitter_ratio,
        )

        delay += jitter

        if retry_after is not None:
            delay = max(delay, float(retry_after))

        return delay
