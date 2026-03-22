from google import genai
import os

client = genai.Client(api_key=os.getenv("AIzaSyBYhAyQ1s8l7K9qH99Nv3hU6vq0CQmprxk"))

text = "Ich gehe nach Hause und es ist gut."

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=f"""
Verbessere diesen Text stilistisch.
NICHT Inhalt ändern!

{text}
"""
)

print(response.text)