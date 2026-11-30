import os
import time
from flask import Flask, render_template, request, jsonify
from google import genai

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    resume_text = data.get("resume", "").strip()
    job_role = data.get("job_role", "General Role").strip()

    if not resume_text:
        return jsonify({"error": "Please paste your resume text first."}), 400

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return jsonify({"error": "GEMINI_API_KEY environment variable is missing."}), 500

    client = genai.Client(api_key=api_key)

    prompt = f"""You are an expert career coach and ATS resume reviewer.
Analyze the following resume for the target role: {job_role}.

Provide clear, actionable feedback in these sections:
1. Overall Score (out of 10) & First Impression
2. Top Strengths (3 bullet points)
3. Key Improvements Needed (3-5 bullet points)
4. Missing Keywords / Skills for {job_role}
5. Rewritten Example (pick 1 weak bullet point from the resume and rewrite it strongly)

Resume:
{resume_text}
"""

    last_error = ""
    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-3.8-flash",
                contents=prompt
            )
            return jsonify({"feedback": response.text})
        except Exception as e:
            last_error = str(e)
            if "503" in last_error or "UNAVAILABLE" in last_error:
                time.sleep(3)  # 3 second wait karke dobara try karega
                continue
            return jsonify({"error": f"AI Error: {last_error}"}), 500

    return jsonify({"error": "Server abhi bahut busy hai. Kripya 10 second baad dobara try karein."}), 503

if __name__ == "__main__":
    app.run(debug=True)
