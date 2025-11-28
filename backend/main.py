from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
 
from agent import build_agent

from dotenv import load_dotenv
from llm import GUARDRAIL_PROMPT, guard_model
import httpx
load_dotenv()
 
app = FastAPI(title="Release Notes Agent Backend")
client = httpx.Client(verify=False)
 
# Allow Streamlit frontend to hit this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # for hackathon simplicity; tighten in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
 
agent = build_agent()
 
 
class ReleaseRequest(BaseModel):
    owner: str
    repo: str
    base: str
    head: str
    extra_context: str | None = None
 
 
class ReleaseResponse(BaseModel):
    markdown: str
 
 
@app.get("/health")
def health_check():
    return {"status": "ok"}
 
 
@app.post("/generate", response_model=ReleaseResponse)
def generate_release_notes(req: ReleaseRequest):
    """
    Orchestrate the LangChain agent to produce release notes.
 
    The agent is instructed to:
    - use the GitHub tool to fetch commits between base and head
    - then summarise into Markdown release notes
    """


    def is_allowed(user_query: str) -> bool:
        response = guard_model.invoke([("user", f"{GUARDRAIL_PROMPT}\nUser: {user_query}")])
        return response.content.strip().upper() == "ALLOW"


    raw_query = f"{req.owner}/{req.repo} {req.base} {req.head} {req.extra_context or ''}"

    if not is_allowed(raw_query):
        return ReleaseResponse(
            markdown="❌ **Your query is not related to release notes or commit analysis.**\n"
                     "Please provide repository details, commit ranges, or release-related context."
        )
    

    user_input = (
        f"Generate release notes for repository {req.owner}/{req.repo} "
        f"between revisions {req.base} and {req.head}.\n"
        f"Use the 'fetch_commits' tool to get commit messages.\n"
        "After you have the commit list, produce the final release notes as described "
        "in the system prompt.\n"
        "\nRepo Details"
        f"owner: {req.owner}\n"
        f"repo: {req.repo}\n"
        f"base: {req.base}\n"
        f"head: {req.head}"
    )
    print(user_input)



    if req.extra_context:
        user_input += f"\nAdditional user-provided context:\n{req.extra_context}\n"
 
    result = agent.invoke({"messages": [{
        "role":"user",
        "content": user_input
    }]})
 
    # By default the new agent API returns a dict with "output"
    print(result)
    markdown = result["messages"][-1].content
 
    return ReleaseResponse(markdown=markdown)