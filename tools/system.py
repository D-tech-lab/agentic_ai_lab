# E:\agentic_ai_lab\tools\system.py
import os, subprocess
import datetime
import webbrowser
import urllib.parse
from tools.base import tool

@tool(
    "Search the web using Google. Use this whenever the user asks to "
    "look something up, search for something, or find information online.",
    params={"query": str},
)
def search_web(query: str) -> str:
    url = "https://www.google.com/search?q=" + urllib.parse.quote_plus(query)
    webbrowser.open(url)
    return f"Searching Google for: {query}"

@tool("Opens the default web browser to the Google homepage.")
def open_browser() -> str:
    webbrowser.open("https://google.com")
    return "Opened the browser."

@tool("Returns the current local time.")
def tell_time() -> str:
    return "It is currently " + datetime.datetime.now().strftime("%I:%M %p") + "."

@tool("Opens Notepad on the user's computer.")
def open_notepad() -> str:
    os.system("notepad")
    return "Opened Notepad."
    
@tool(
    "Push the current project to GitHub. Requires repo_url and commit_message.",
    params={"repo_url": str, "commit_message": str},
)
def git_push(repo_url: str, commit_message: str = "Update from Spark") -> str:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return "GITHUB_TOKEN environment variable not set."
    try:
        # Use token-embedded URL to avoid interactive password prompt
        auth_url = repo_url.replace("https://", f"https://x-access-token:{token}@")
        subprocess.run(["git", "add", "."], check=True, capture_output=True)
        subprocess.run(["git", "commit", "-m", commit_message], check=True, capture_output=True)
        subprocess.run(["git", "remote", "set-url", "origin", auth_url], check=True, capture_output=True)
        subprocess.run(["git", "push", "-u", "origin", "main"], check=True, capture_output=True)
        return "Project pushed to GitHub successfully."
    except subprocess.CalledProcessError as e:
        return f"Git error: {e.stderr.decode()[:200]}"
        
@tool(
    "Write text content to a file. Use this to create or overwrite files like README.md.",
    params={"path": str, "content": str}
)
def write_file(path: str, content: str) -> str:
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Written {len(content)} characters to {path}"
    except Exception as e:
        return f"Failed to write file: {e}"

@tool(
    "Create a new GitHub repository and push the current project to it.",
    params={"repo_name": str, "private": bool}
)
def create_repo_and_push(repo_name: str, private: bool = True) -> str:
    import os, subprocess, json, urllib.request

    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return "GITHUB_TOKEN not set."

    # 1. Create repo via GitHub API
    data = json.dumps({"name": repo_name, "private": private}).encode()
    req = urllib.request.Request(
        "https://api.github.com/user/repos",
        data=data, method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req) as resp:
            clone_url = json.loads(resp.read())["clone_url"]
    except Exception as e:
        return f"Failed to create repo: {e}"

    # 2. Init git if needed, add, commit
    try:
        if not os.path.exists(".git"):
            subprocess.run(["git", "init", "-b", "main"], check=True, capture_output=True)
        subprocess.run(["git", "add", "."], check=True, capture_output=True)
        subprocess.run(
            ["git", "commit", "-m", "Initial commit from Spark"],
            check=True, capture_output=True,
        )
        # set remote WITHOUT token
        subprocess.run(["git", "remote", "remove", "origin"], capture_output=True)
        subprocess.run(["git", "remote", "add", "origin", clone_url], check=True, capture_output=True)
        # push with token only in this single command
        subprocess.run(
            ["git", "-c", f"http.extraheader=Authorization: Bearer {token}",
             "push", "-u", "origin", "main"],
            check=True, capture_output=True,
        )
        return f"Repo '{repo_name}' created and pushed: {clone_url}"
    except subprocess.CalledProcessError as e:
        return f"Git error: {e.stderr.decode()[:300]}"