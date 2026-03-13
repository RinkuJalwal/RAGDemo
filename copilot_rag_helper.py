"""
Copilot RAG Helper — API-key-free automation via VS Code Copilot

This module lets you run the full RAG-powered automation pipeline
WITHOUT any external API key. It works by:

  1. Using local FAISS vector search to retrieve relevant website docs
  2. Returning the composed prompt so Copilot (Claude Opus 4.6) can
     generate the execution plan — Copilot IS the LLM
  3. Providing helpers to parse the plan and feed it to MCPExecutor

Typical Copilot Chat usage:
    >>> from copilot_rag_helper import retrieve_context, get_plan_prompt
    >>> ctx = retrieve_context("Fill first name as Alice on contact info page")
    >>> prompt = get_plan_prompt("Fill first name as Alice", ctx)
    # Copilot processes the prompt above and returns JSON plan
    # Then execute: executor.execute_plan(plan)

Or use the all-in-one helper:
    >>> from copilot_rag_helper import prepare_task
    >>> result = prepare_task("Fill first name as Alice on contact info page")
    # result contains 'prompt' and 'rag_context'
"""

import sys
import os
import json
from typing import Dict, Any, Optional

# Ensure project root is on sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.vectorstore import FaissVectorStore
from src.config import get_config


# ── Module-level lazy singleton ────────────────────────────────────────────────

_vectorstore: Optional[FaissVectorStore] = None


def _get_vectorstore() -> FaissVectorStore:
    """Initialise (or return cached) vector store — no API key needed."""
    global _vectorstore
    if _vectorstore is None:
        cfg = get_config()
        vs_path = cfg.rag.vectorstore_path
        emb_model = cfg.rag.embedding_model

        _vectorstore = FaissVectorStore(vs_path, emb_model)
        faiss_path = os.path.join(vs_path, "faiss.index")
        meta_path = os.path.join(vs_path, "metadata.pkl")

        if os.path.exists(faiss_path) and os.path.exists(meta_path):
            _vectorstore.load()
            print(f"[RAG Helper] Loaded vector store from {vs_path}")
        else:
            # Build from docs if no index exists yet
            from src.data_loader import load_all_documents
            docs = load_all_documents(cfg.rag.website_docs_dir)
            if docs:
                _vectorstore.build_from_documents(docs)
                print(f"[RAG Helper] Built vector store with {len(docs)} documents")
            else:
                print("[RAG Helper] WARNING: No documents found — RAG context will be empty")
    return _vectorstore


# ── Public API ─────────────────────────────────────────────────────────────────


def retrieve_context(query: str, top_k: int = 5) -> str:
    """
    Retrieve relevant website documentation for a query.

    This runs locally (FAISS + sentence-transformers) — no API key needed.

    Args:
        query: Natural-language description of what you want to automate.
        top_k: Number of relevant docs to return.

    Returns:
        Concatenated context string from the best-matching documents.
    """
    vs = _get_vectorstore()
    results = vs.query(query, top_k=top_k)
    contexts = []
    for r in results:
        if r["metadata"]:
            text = r["metadata"].get("text", "")
            if text:
                contexts.append(text)
    return "\n\n---\n\n".join(contexts)


def get_plan_prompt(
    user_intent: str,
    rag_context: str,
    current_url: Optional[str] = None,
    test_data_context: Optional[str] = None,
) -> str:
    """
    Build the LLM prompt that Copilot should process to produce a plan.

    Returns the full prompt string; Copilot (Claude Opus 4.6) generates
    the JSON execution plan from it.
    """
    url_section = f"\nCurrent URL: {current_url}" if current_url else ""
    test_data_section = ""
    if test_data_context:
        test_data_section = f"""\n<test_data>
IMPORTANT: When filling form fields, use EXACTLY these values (do NOT invent or change them):

{test_data_context}
</test_data>"""

    prompt = f"""You are a browser automation expert specialising in Playwright MCP commands.
Generate a precise, resilient execution plan as JSON.

<user_intent>
{user_intent}
</user_intent>

<website_documentation>
{rag_context}
</website_documentation>
{url_section}{test_data_section}

<available_commands>
- playwright_navigate(url)
- playwright_click(selector, fallbacks)
- playwright_fill(selector, value, fallbacks)
- playwright_select(selector, value, fallbacks)
- playwright_get_visible_html()
- playwright_screenshot(name)
- playwright_evaluate(script)
- playwright_press_key(key, selector)
- playwright_hover(selector, fallbacks)
</available_commands>

<test_execution_rules>
CRITICAL: Follow these automation rules strictly for every execution plan:

1. NAVIGATION RULES:
   - NEVER use direct URLs for navigation
   - Always navigate through the application UI flow (click links, buttons, menus)
   - Use the documented page navigation paths from the website documentation

2. BROWSER HANDLING:
   - Always start a fresh browser instance for each new functional test case execution
   - Always close the browser after task completion to free up resources
   - Do NOT reuse browser sessions across test cases

3. USER REGISTRATION HANDLING:
   - Whenever a new user registration is performed, store the generated email and password in "UserDetails.json"
   - Update the file immediately after successful registration
   - The UserDetails.json format should include: email, password, registered_on date, and any user details

4. LOGIN / SIGN-IN HANDLING:
   - For any functional test case involving login or sign-in:
     * Always retrieve the email and password from "UserDetails.json"
     * Do NOT create new credentials unless the test case explicitly requires new user registration
     * Use the most recently registered user credentials by default
</test_execution_rules>

<selector_resilience_rules>
1. Prefer stable IDs (#textFNAM), name attrs, ARIA labels, semantic classes.
2. Avoid data-testid hashes, deep paths, generated class names.
3. ALWAYS include a "fallbacks" array for click/fill/select/hover.
4. Use fallbacks from documentation if available.
</selector_resilience_rules>

Return ONLY valid JSON:
{{
  "steps": [
    {{
      "action": "playwright_command_name",
      "params": {{
        "selector": "primary_selector",
        "fallbacks": ["alt1", "alt2"],
        "value": "optional"
      }},
      "description": "What this step does"
    }}
  ],
  "strategy": "documented_selectors" | "dynamic_discovery",
  "explanation": "Brief approach description"
}}"""
    return prompt


def prepare_task(
    user_intent: str,
    top_k: int = 5,
    current_url: Optional[str] = None,
    test_data_context: Optional[str] = None,
) -> Dict[str, Any]:
    """
    All-in-one: retrieve RAG context + compose the prompt.

    Returns a dict with:
      - rag_context: the retrieved documentation
      - prompt: the full prompt for Copilot to process
      - user_intent: echo of the input

    No API key needed — Copilot is the LLM.
    """
    print(f"\n[RAG Helper] Preparing task: {user_intent}")

    rag_ctx = retrieve_context(user_intent, top_k=top_k)
    if not rag_ctx:
        rag_ctx = "No specific documentation available. Use dynamic HTML analysis."

    prompt = get_plan_prompt(user_intent, rag_ctx, current_url, test_data_context)

    print(f"[RAG Helper] Retrieved {len(rag_ctx.split('---'))} context documents")
    print(f"[RAG Helper] Prompt ready ({len(prompt)} chars) — pass to Copilot for plan generation")

    return {
        "user_intent": user_intent,
        "rag_context": rag_ctx,
        "prompt": prompt,
    }


def parse_plan_json(raw_response: str) -> Dict[str, Any]:
    """
    Parse a JSON execution plan from Copilot's raw text response.

    Handles markdown code fences and leading/trailing text.
    """
    content = raw_response.strip()
    if "```json" in content:
        content = content.split("```json")[1].split("```")[0].strip()
    elif "```" in content:
        content = content.split("```")[1].split("```")[0].strip()
    if "{" in content:
        start = content.index("{")
        end = content.rindex("}") + 1
        content = content[start:end]
    return json.loads(content)


# ── CLI demo ───────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    if len(sys.argv) > 1:
        intent = " ".join(sys.argv[1:])
    else:
        intent = "Fill in first name as Alice and last name as Johnson on the contact info page"

    result = prepare_task(intent)
    print("\n" + "=" * 80)
    print("PROMPT FOR COPILOT (paste into Copilot Chat or let it use directly):")
    print("=" * 80)
    print(result["prompt"])
