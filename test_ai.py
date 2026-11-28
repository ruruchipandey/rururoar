import asyncio
from ai_handler import get_ai_response

async def main():
    question = "Explain what a heat exchanger is in two sentences."

    print("Sending question to OpenRouter...\n")

    answer = await get_ai_response(question)

    print("AI RESPONSE:")
    print(answer)

asyncio.run(main())
