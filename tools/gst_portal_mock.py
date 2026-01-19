import requests
from logs.logger import get_logger


class GSTPortalClient:
    """
    Client for interacting with the mock GST Portal API.
    """

    BASE_URL = "http://localhost:8080/api/gst"
    API_KEY = "test-api-key-12345"

    def __init__(self):
        self.logger = get_logger("GSTPortalClient")

    def validate_gstin(self, gstin: str) -> dict:
        """
        Validates a GSTIN using the mock GST portal.
        """

        url = f"{self.BASE_URL}/validate-gstin"
        headers = {"X-API-Key": self.API_KEY}
        payload = {"gstin": gstin}

        self.logger.info(
            f"Calling GST Portal API | validate-gstin | GSTIN={gstin}"
        )

        try:
            response = requests.post(
                url, json=payload, headers=headers, timeout=5
            )

            data = response.json()

            self.logger.info(
                f"GST Portal response | GSTIN={gstin} | Response={data}"
            )

            return data

        except Exception as e:
            self.logger.error(
                f"GST Portal API call failed for GSTIN={gstin} | Error={str(e)}"
            )
            return {
                "valid": False,
                "error": "API_ERROR",
                "message": str(e)
            }
