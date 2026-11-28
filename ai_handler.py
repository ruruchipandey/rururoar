import asyncio
import logging
import time

from openai import (
    AsyncOpenAI,
    APITimeoutError,
    APIConnectionError,
    APIStatusError,
    RateLimitError
)

from config import OPENROUTER_API_KEY


# ---------------- LOGGING ----------------

logger = logging.getLogger("rururoar.ai")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%H:%M:%S"
)


# ---------------- OPENROUTER CLIENT ----------------

client = AsyncOpenAI(
    api_key=OPENROUTER_API_KEY,
    base_url="https://openrouter.ai/api/v1",
    timeout=20.0,
    max_retries=0
)

MODEL = "openrouter/free"

MAX_ATTEMPTS = 2
RETRY_DELAY = 2


# ---------------- AI RESPONSE HANDLER ----------------

async def get_ai_response(messages):

    start_time = time.perf_counter()

    if not messages:
        logger.warning("Request rejected: empty message list")
        return "Please give me something to respond to! 💗"

    valid_messages = [
        message for message in messages
        if isinstance(message.get("content"), str)
        and message["content"].strip()
    ]

    if not valid_messages:
        logger.warning("Request rejected: no usable message content")
        return "I didn't receive a message. Try again! 💗"

    logger.info(
        "AI request started | model=%s | messages=%d",
        MODEL,
        len(valid_messages)
    )

    for attempt in range(1, MAX_ATTEMPTS + 1):

        attempt_start = time.perf_counter()

        try:
            logger.info(
                "Attempt %d/%d started",
                attempt,
                MAX_ATTEMPTS
            )

            response = await asyncio.wait_for(
                client.chat.completions.create(
                    model=MODEL,
                    messages=valid_messages
                ),
                timeout=25
            )

            answer = response.choices[0].message.content

            if not answer or not answer.strip():
                logger.warning("OpenRouter returned an empty response")
                return "I received an empty response. Please try again! 💗"

            elapsed = time.perf_counter() - start_time

            logger.info(
                "AI request successful | elapsed=%.2fs",
                elapsed
            )

            return answer.strip()

        except (asyncio.TimeoutError, APITimeoutError) as error:

            logger.warning(
                "Attempt %d timed out after %.2fs",
                attempt,
                time.perf_counter() - attempt_start
            )

            error_message = "OpenRouter took too long to respond."

        except (APIConnectionError, RateLimitError) as error:

            logger.warning(
                "Temporary OpenRouter error | attempt=%d | error=%s",
                attempt,
                type(error).__name__
            )

            error_message = "OpenRouter is temporarily unavailable."

        except APIStatusError as error:

            status = error.status_code

            logger.error(
                "OpenRouter API error | status=%s | attempt=%d",
                status,
                attempt
            )

            if status >= 500 or status == 429:
                error_message = "OpenRouter is temporarily unavailable."
            else:
                logger.exception("Non-retryable API error")
                return f"OpenRouter rejected the request (HTTP {status})."

        except Exception:

            logger.exception("Unexpected AI handler error")
            return "Something went wrong while generating the response."

        if attempt < MAX_ATTEMPTS:

            logger.info(
                "Retrying in %d seconds...",
                RETRY_DELAY
            )

            await asyncio.sleep(RETRY_DELAY)

    elapsed = time.perf_counter() - start_time

    logger.error(
        "AI request failed after %d attempts | elapsed=%.2fs",
        MAX_ATTEMPTS,
        elapsed
    )

    return (
        f"⚠️ {error_message} "
        "I tried twice but couldn't get a response. Please try again shortly."
    )
