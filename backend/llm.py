from langchain_openai import ChatOpenAI
import httpx
import tiktoken

from langchain_openai import AzureChatOpenAI





import os
tiktoken_cache_dir = "./token"
os.environ["TIKTOKEN_CACHE_DIR"] = tiktoken_cache_dir

client = httpx.Client(verify=False)

llm = ChatOpenAI(
    base_url="https://genailab.tcs.in",
    model="azure/genailab-maas-gpt-4o",
    api_key="sk-Y6nk0IEDaWFKkCYein7xsg",
    http_client=client
)


guard_model = ChatOpenAI(
    base_url="https://genailab.tcs.in",
    model="azure/genailab-maas-gpt-4o-mini",
    api_key="sk-Y6nk0IEDaWFKkCYein7xsg",
    http_client=client
)

print(llm.invoke("hi"))





GUARDRAIL_PROMPT = """
You are a classifier.

Determine if the user's input is relevant to software releases, commit messages, pull requests,
issue trackers, changelogs, deployment tags, or release note generation.

If the query IS related, respond ONLY with:
ALLOW

If the query is NOT related, respond ONLY with:
DENY

Examples of ALLOW:
- "generate release notes for these commits"
- "summarize PR changes"
- "fetch commit history"
- "create changelog"
- "what changed since version 1.0.2?"
- "fixes in the last release"

Examples of DENY:
- "write a poem"
- "what is the weather"
- "explain quantum mechanics"
- "tell me a joke"

Your response must be ONLY 'ALLOW' or 'DENY'.
"""




