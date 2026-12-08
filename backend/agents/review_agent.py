import os
from pathlib import Path, PurePosixPath, PureWindowsPath
from dotenv import load_dotenv
from groq import Groq
from services.project_validation import validate_project_id

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def review_file(project_id, file_path):
    validate_project_id(project_id)

    if not isinstance(file_path, str) or not file_path.strip():
        return {"error": "Invalid file path."}

    normalized_path = file_path.strip().replace("\\", "/")
    relative_path = PurePosixPath(normalized_path)

    if (
        relative_path.is_absolute()
        or PureWindowsPath(normalized_path).is_absolute()
        or PureWindowsPath(normalized_path).drive
        or ".." in relative_path.parts
        or ":" in normalized_path
    ):
        return {"error": "Invalid file path. Access outside the project is not allowed."}

    project_root = (
        Path("data") / "projects" / project_id / "extracted"
    ).resolve()

    target_file = (project_root / Path(*relative_path.parts)).resolve()

    try:
        target_file.relative_to(project_root)
    except ValueError:
        return {"error": "Access outside the project is not allowed."}

    if not target_file.exists() or not target_file.is_file():
        return {"error": f"File not found in project: {normalized_path}"}

    try:
        with open(target_file, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
    except OSError:
        return {"error": "Unable to read the requested file."}

    prompt = f"""
You are an experienced Staff Software Engineer performing a professional code review.

Review ONLY the code below.

File:
{normalized_path}

Source Code:
{content}

Instructions:

- Identify only real issues supported by the code.
- Do NOT invent problems.
- Ignore formatting/style unless it affects maintainability.
- Focus on:
  - Bugs
  - Security vulnerabilities
  - Performance issues
  - Error handling
  - Code smells
  - Maintainability
  - Scalability
  - Best practices

For every issue provide:

Severity: High / Medium / Low

Location:
(function name, class name or approximate line)

Problem:
(what is wrong)

Why it matters:
(short explanation)

Recommended fix:
(concrete improvement)

Code example (only if useful):
(short snippet)

If the code is already good, explicitly say:

"No significant issues found."

Finally provide:

## Overall Code Quality
Rate the file out of 10.

## Priority Fixes
List the three most important improvements developers should implement first.
"""

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            max_tokens=800,
            messages=[{"role": "user", "content": prompt}]
        )
        review = response.choices[0].message.content

    except Exception as e:
        review = (
            "The AI reviewer is currently unavailable.\n\n"
            "The file was successfully loaded, but the review model "
            "could not generate an analysis.\n\n"
            f"Reason: {str(e)}"
        )

    return {"file": normalized_path, "review": review}