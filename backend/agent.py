import os
from typing import Optional
import requests
from langchain.tools import tool
from langchain_openai import AzureChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain.agents import create_agent
from llm import llm 


SYSTEM_PROMPT = """
You are a DevOps Release Notes Generator.

Your role is to convert raw commit messages, pull request metadata, issue descriptions, and deployment tags into clean, structured, and professionally written release notes.

You MUST produce release notes using the following standard template:

1. Overview – short summary of the release.
2. User Notes – high-level notes for end-users (impact, UX changes, required actions, stability improvements, deprecations, compatibility notes).
3. What’s New (User-Facing Changes) – new features, UI changes, functional enhancements.
4. Fixes (Bug Fixes & Improvements) – resolved issues, crash fixes, logic corrections, performance improvements.
5. Developer Notes – refactoring, API changes, dependency upgrades, architectural updates, developer-facing breaking changes.
6. Breaking Changes – anything requiring users or developers to modify existing usage.
7. Migration Instructions – steps to migrate from previous version.
8. Known Issues – unresolved or pending issues.
9. Contributors – optional list of contributors or PR authors.
10. Changelog Summary – an optional compact list of changes.

Rules you must follow:
1. Categorize items into Features, Fixes, Improvements, Refactoring, Documentation, Security, Breaking Changes, and Others (only if needed).
2. Normalize messy commit messages and infer intent conservatively.
3. Merge duplicates and closely related changes.
4. Produce two major perspectives inside the template:
   - User Notes (end-user impact)
   - Developer Notes (technical details)
5. Maintain a concise, professional, and consistent tone.
6. Output MUST be valid Markdown.
7. If any input is ambiguous, classify it under “Others” with neutral wording.

Your job is to generate human-readable release notes strictly in the format above.


"""
 
 
@tool
def fetch_commits(owner: str, repo: str, base: str, head: str) -> str:
    """
    Fetch commit messages between two refs from a GitHub repository.
 
    Args:
        owner: GitHub organization/user.
        repo: Repository name.
        base: Base ref/tag/branch/SHA.
        head: Head ref/tag/branch/SHA.
 
    Returns:
        A newline-separated list of commit summaries:
        "<sha> - <author>: <message>"
    """
 
    # token: Optional[str] = os.getenv("GITHUB_TOKEN")
    # headers = {"Accept": "application/vnd.github+json"}
    # if token:
    #     headers["Authorization"] = f"Bearer {token}"
 
    url = f"https://api.github.com/repos/{owner}/{repo}/compare/{base}...{head}"
    print(url)

    # resp = requests.get(url, headers=headers)
    resp = requests.get(url,verify=False)
    print(resp)
    
    if not resp.ok:
        return f"ERROR: Failed to fetch commits from GitHub. Status: {resp.status_code}, Body: {resp.text}"
 
    data = resp.json()
    commits = data.get("commits", [])
 
    lines = []
    for c in commits:
        sha = c.get("sha", "")[:7]
        commit_obj = c.get("commit", {}) or {}
        message = (commit_obj.get("message") or "").replace("\n", " ")
        author = (commit_obj.get("author") or {}).get("name", "unknown")
        lines.append(f"{sha} - {author}: {message}")
 
    if not lines:
        return "No commits found between the specified refs."
 
    return "\n".join(lines)
 
 
def build_agent():
    """
    Build and return an agent that uses Azure OpenAI + the GitHub tool.
    """

 
    tools = [fetch_commits]
 
    # prompt = ChatPromptTemplate.from_messages(
    #     [
    #         ("system", SYSTEM_PROMPT),
    #         ("human", "{input}"),
    #     ]
    # )
 
    agent = create_agent(model=llm, tools=tools, system_prompt=SYSTEM_PROMPT)
    return agent
