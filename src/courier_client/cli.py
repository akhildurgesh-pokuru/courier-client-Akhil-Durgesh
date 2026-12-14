"""Command-line interface for the courier client."""

import argparse
import logging
import sys

from datetime import timezone

from courier_client.client import FastShipClient
from courier_client.errors import CourierError


def positive_int(value: str) -> int:            #method used for validating paging size
    """Validate a positive integer argument."""

    try:
        number = int(value)

    except ValueError as error:
        raise argparse.ArgumentTypeError(
            "Expected an integer"
        ) from error

    if number <= 0:
        raise argparse.ArgumentTypeError(
            "Value must be greater than zero"
        )

    return number



def build_parser() -> argparse.ArgumentParser:
    """Create the courier command-line argument parser."""

    parser = argparse.ArgumentParser(
        prog="courier",
        description="FastShip courier integration CLI",
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    # Track command
    track_parser = subparsers.add_parser(
        "track",
        help="Track a shipment",
    )

    track_parser.add_argument(
        "awb",
        help="Shipment AWB number",
    )

    # Cancel command
    cancel_parser = subparsers.add_parser(
        "cancel",
        help="Cancel a shipment",
    )

    cancel_parser.add_argument(
        "awb",
        help="Shipment AWB number",
    )

    # List command
    list_parser = subparsers.add_parser(
        "list",
        help="List shipments",
    )

    list_parser.add_argument(
        "--status",
        default=None,
        help="Filter shipments by status",
    )

    list_parser.add_argument(
        "--page-size",
        type=positive_int,
        default=100,
        help="Number of shipments per page",
    )

    return parser


def handle_track(
    client: FastShipClient,
    awb: str,
) -> None:
    """Track a shipment and display its latest event."""

    tracking = client.track(awb)

    if tracking.events:

        latest = max(
            tracking.events,
            key=lambda event: event.ts,
        )

        timestamp = latest.ts.astimezone(
            timezone.utc
        ).strftime(
            "%Y-%m-%d %H:%M UTC"
        )

        print(
            f"{tracking.awb} "
            f"{tracking.status} "
            f"{tracking.last_event} "
            f"({timestamp})"
        )

    else:

        print(
            f"{tracking.awb} "
            f"{tracking.status} "
            f"{tracking.last_event}"
        )


def handle_cancel(
    client: FastShipClient,
    awb: str,
) -> None:
    """Cancel a shipment and display the result."""

    result = client.cancel(awb)

    if result:
        print(
            f"Shipment {awb} cancelled successfully"
        )


def handle_list(
    client: FastShipClient,
    status: str | None,
    page_size: int,
) -> None:
    """List shipments using lazy pagination."""

    for shipment in client.iter_shipments(
        status=status,
        page_size=page_size,
    ):
        print(
            f"{shipment.awb} "
            f"{shipment.status} "
            f"{shipment.eta}"
        )


def main(
    argv: list[str] | None = None,
) -> int:
    """Execute the selected courier CLI command."""

    parser = build_parser()

    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s %(message)s",
        stream=sys.stderr,
    )

    try:
        client = FastShipClient.from_env()

    except ValueError:
        print(
            "Error: FASTSHIP_TOKEN is required",
            file=sys.stderr,
        )
        return 1

    try:

        if args.command == "track":

            handle_track(
                client,
                args.awb,
            )

        elif args.command == "cancel":

            handle_cancel(
                client,
                args.awb,
            )

        elif args.command == "list":

            handle_list(
                client,
                args.status,
                args.page_size,
            )

        return 0

    except CourierError as error:

        print(
            f"Error: {error}",
            file=sys.stderr,
        )

        return 1

    finally:

        client.close()


if __name__ == "__main__":
    raise SystemExit(main())