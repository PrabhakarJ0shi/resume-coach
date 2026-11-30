import os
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

    try:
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

        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt
        )

        return jsonify({"feedback": response.text})

    except Exception as e:
        return jsonify({"error": f"AI Error: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(debug=True)
