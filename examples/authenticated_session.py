from courier_client import FastShipClient


def main() -> None:
    """Demonstrate authenticated client configuration."""

    client = FastShipClient.from_env()

    try:
        headers = client.safe_headers()

        print("Base URL:", client.base_url)
        print("Timeout:", client.timeout)

        print(headers["User-Agent"])
        print(headers["Authorization"])

    finally:
        client.close()


if __name__ == "__main__":
    main()