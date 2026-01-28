import openai
import os

openai.api_key = os.getenv("OPENAI_API_KEY")

def generate_game(prompt: str):
    system_prompt = """
    You are a game designer AI.
    Return ONLY valid JSON.
    Create a 2D browser game configuration.
    """

    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ]
    )

    return response.choices[0].message.content
