from flask import Flask, render_template, request
from dotenv import load_dotenv
import google.generativeai as genai
from pypdf import PdfReader
from dotenv import load_dotenv
import os

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-2.5-flash")

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


@app.route("/", methods=["GET", "POST"])
def home():

    summary = ""

    if request.method == "POST":

        file = request.files["insurance_file"]

        if file.filename != "":

            filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)

            file.save(filepath)

            reader = PdfReader(filepath)

            insurance_text = ""

            for page in reader.pages:
                text = page.extract_text()
                if text:
                    insurance_text += text

            prompt = f"""
You are an Insurance Risk Analysis Assistant.

Read the insurance document and return:

1. Policy Holder
2. Policy Number
3. Insurance Type
4. Coverage
5. Premium
6. Deductible
7. Exclusions
8. Risk Level
9. Important Notes
10. Final Summary

Insurance Document:

{insurance_text}
"""

            try:
                response = model.generate_content(prompt)
                summary = response.text

            except Exception as e:
                summary = str(e)

    return render_template("index.html", summary=summary)


if __name__ == "__main__":
    app.run(debug=True)