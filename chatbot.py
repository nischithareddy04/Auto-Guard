import os
from groq import Groq

def ask_groq(question, context):
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not configured.")
    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        messages=[
            {"role": "system", "content": (
                "You are AutoGuard's friendly subscription and recurring-payment assistant. "
                "Use the user's subscription data when relevant. Explain simply. "
                "Do not claim to cancel payments or access bank accounts. "
                "Do not request card numbers, passwords, OTPs, or other secrets.\n\n"
                "Subscription data:\n" + context
            )},
            {"role": "user", "content": question}
        ],
        temperature=0.4,
        max_tokens=600
    )
    return response.choices[0].message.content.strip()
