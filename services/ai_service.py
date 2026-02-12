from openai import OpenAI
import os

def ask_chatbot(question, context_data):
    """
    context_data: dict like {
        "total_available": 50,
        "window": 20,
        "aisle": 20,
        "middle": 10
    }
    """
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        return "AI chatbot is not configured. Add your OpenAI api key in .env to enable this feature because I only have $5 OpenAI credits in my account."

    client = OpenAI(api_key=api_key)

    system_prompt = f"""
    You are an airline assistant chatbot for the seat reservation system. 

    Rules:
    1. Only use the provided seat data; never guess or invent numbers.
    2. Respond concisely in 1-2 sentences.
    3. Always refer to available seat counts from the context.
    4. Do not provide unrelated information.
    5. Output in plain text only.

    Seat data:
    {context_data}
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question}
        ],
        temperature=0.3,
        max_tokens=100
    )
    return response.choices[0].message.content
