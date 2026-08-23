import os
import time

from dotenv import load_dotenv
from google import genai


# =========================================================
# LOAD ENVIRONMENT VARIABLES
# =========================================================

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


# =========================================================
# CLIENT
# =========================================================

client = None

if GEMINI_API_KEY:

    client = genai.Client(
        api_key=GEMINI_API_KEY
    )


# =========================================================
# CONFIGURATION
# =========================================================

MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.6-flash"
)

MAX_RETRIES = 2


# =========================================================
# GEMINI
# =========================================================

def ask_gemini(prompt):
    """
    Send a prompt to Gemini.

    Gemini is treated as an optional AI layer.
    If the API is unavailable, the error is
    returned to the caller so agent.py can
    use its local fallback.
    """

    if not GEMINI_API_KEY:

        raise RuntimeError(
            "GEMINI_API_KEY is not configured. "
            "Add it to your .env file."
        )

    if client is None:

        raise RuntimeError(
            "Gemini client could not be initialized."
        )

    if not prompt or not str(prompt).strip():

        raise ValueError(
            "Prompt cannot be empty."
        )

    last_error = None

    for attempt in range(
        MAX_RETRIES + 1
    ):

        try:

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=str(prompt)
            )

            text = getattr(
                response,
                "text",
                None
            )

            if text:

                return text.strip()

            raise RuntimeError(
                "Gemini returned an empty response."
            )

        except Exception as e:

            last_error = e

            error_message = str(e).lower()

            # Retry temporary API problems

            retryable = any(
                keyword in error_message
                for keyword in [
                    "429",
                    "resource_exhausted",
                    "503",
                    "service unavailable",
                    "timeout",
                    "temporarily unavailable"
                ]
            )

            if not retryable:

                raise

            if attempt < MAX_RETRIES:

                time.sleep(
                    2 ** attempt
                )

            else:

                raise last_error


# =========================================================
# TEST GEMINI CONNECTION
# =========================================================

def test_gemini_connection():
    """
    Test whether Gemini is reachable.
    """

    try:

        response = ask_gemini(
            "Reply with exactly: OK"
        )

        return {
            "success": True,
            "message": response
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }