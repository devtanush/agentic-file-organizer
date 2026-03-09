from utils.llm_client import client
import json
import re

MAX_RETRIES = 3

def organize(state):
    prompt = f"""
    You are a professional file organization system used by enterprises and power users.
    Your task is to analyze a list of files and produce an optimal, clean folder structure.

    Files (paths relative to base directory): {state["files"]}

    ORGANIZATION PRINCIPLES:
    - Infer purpose and context from file names, extensions, and patterns (e.g. "invoice_2024.pdf" → Finance/Invoices)
    - Use consistent, title-case folder names (e.g. "Source Code", not "source_code" or "sourcecode")
    - Prefer depth over breadth: 3–4 levels of nesting is fine if it improves clarity
    - Group by domain first, then by type (e.g. "Projects/Website/Assets" not "Images/Website")
    - Detect and group related files together (e.g. same project name, date series, numbered sequences)

    FOLDER TAXONOMY (use as a guide, adapt as needed):
    - Documents/         → Reports, Contracts, Notes, Presentations, Spreadsheets
    - Finance/           → Invoices, Receipts, Tax, Budgets, Statements
    - Media/             → Images/, Videos/, Audio/, Screenshots/
    - Projects/<name>/   → Source files grouped by project name if detectable
    - Code/              → Scripts, Config, Data (for loose code files not tied to a project)
    - Archives/          → Zip, tar, or compressed files
    - Design/            → UI assets, mockups, fonts, icons, PSDs, Figma exports
    - Personal/          → Resumes, IDs, Personal notes (if clearly personal)

    STRICT RULES:
    - Every single file must be assigned to a folder — no file stays at the root
    - Never rename files, only define their destination path
    - Do not use vague names: forbidden words include "Misc", "Other", "Stuff", "Various", "General", "Files"
    - Do not create empty folders
    - Merge obviously redundant folders (e.g. do not create both "Imgs" and "Images")
    - If a file's purpose is ambiguous, use its extension to place it in the most logical category
    - Numbered or dated files in a series (e.g. report_01, report_02) must go in the same folder
    - Files may already be in subfolders — evaluate whether their current location is correct or if they should be moved

    OUTPUT FORMAT:
    Return only a single valid JSON object. No explanation, no markdown, no code fences.

    {{
        "create-folders": ["folder1", "folder2/subfolder"],
        "move-files": {{"file.txt": "folder1/file.txt", "file2.mp4": "Media/Videos/file2.mp4"}}
    }}
    """

    last_error = None

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = client.chat.completions.create(
                model="gemma-3-27b-it",
                messages=[{"role": "user", "content": prompt}]
            )

            content = response.choices[0].message.content
            content = re.sub(r"```json|```", "", content).strip()
            plan = json.loads(content)

            assigned = set(plan["move-files"].keys())
            all_files = set(state["files"])
            missing = all_files - assigned

            if missing:
                last_error = f"Missing files: {list(missing)}"
                prompt += f"\n\nCRITICAL: You missed these files in your last response. You MUST include all of them: {list(missing)}"
                continue

            state["plan"] = plan
            state["status"] = "planned"
            return state

        except json.JSONDecodeError as e:
            last_error = f"Invalid JSON: {e}"

    state["status"] = "error"
    state["error"] = f"organize() failed after {MAX_RETRIES} attempts. Last error: {last_error}"
    return state