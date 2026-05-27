import os
import openai
from dotenv import load_dotenv

load_dotenv()

client = openai.OpenAI(
  base_url="https://openrouter.ai/api/v1",
  api_key= os.getenv("OPENAI_API_KEY"),
)

client = openai.OpenAI()

def analyze_findings(findings):
    enriched = []
    for item in findings:
        prompt = (
            f"The following vulnerability was detected: {item['name']} - {item['description']}. "
            "Classify it according to OWASP Top 10 and provide a risk mitigation strategy. Answer it in no more than 50 words."
        )
        completion = client.chat.completions.create(
        extra_body={},
        model="deepseek/deepseek-r1-zero:free",
        messages=[
        {
        "role": "user",
        "content": prompt}])

        enriched.append({**item, 'analysis': completion.choices[0].message.content.strip()})

    return enriched
