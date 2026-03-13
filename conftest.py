"""
Pytest configuration and shared fixtures for RAG Automation Testing.

Provides reusable fixtures for:
- WebsiteAutomationAgent (RAG agent)
- MCPExecutor (browser automation executor)
- ScenarioRunner (test scenario orchestration)
- Test data and temporary directories
"""

import os
import sys
import json
import pytest
import logging
from pathlib import Path
from unittest.mock import MagicMock, patch
from typing import Dict, Any, Generator

# Ensure project root is on sys.path
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

logger = logging.getLogger(__name__)


# =============================================================================
# CLI Options
# =============================================================================

def pytest_addoption(parser):
    """Add custom CLI options for test configuration."""
    parser.addoption(
        "--headless",
        action="store_true",
        default=False,
        help="Run browser in headless mode",
    )
    parser.addoption(
        "--slow-mo",
        type=int,
        default=300,
        help="Slow down browser operations (ms)",
    )
    parser.addoption(
        "--base-url",
        type=str,
        default="https://www.myperfectresume.com",
        help="Base URL for the website under test",
    )
    parser.addoption(
        "--landing-page-url",
        type=str,
        default="https://www.myperfectresume.com",
        help="Landing page URL to start every test scenario from",
    )
    parser.addoption(
        "--fresh-session",
        action="store_true",
        default=True,
        help="Start a fresh browser session for each scenario (default: True)",
    )
    parser.addoption(
        "--no-fresh-session",
        action="store_true",
        default=False,
        help="Reuse a single browser session across scenarios",
    )
    parser.addoption(
        "--llm-provider",
        type=str,
        default="copilot",
        choices=["copilot", "anthropic", "groq"],
        help="LLM provider to use ('copilot' requires no API key)",
    )


# =============================================================================
# Environment & Configuration Fixtures
# =============================================================================

@pytest.fixture(scope="session")
def project_root() -> Path:
    """Return the project root directory."""
    return PROJECT_ROOT


@pytest.fixture(scope="session")
def test_config(request) -> Dict[str, Any]:
    """Consolidated test configuration from CLI + environment."""
    return {
        "headless": request.config.getoption("--headless"),
        "slow_mo": request.config.getoption("--slow-mo"),
        "base_url": request.config.getoption("--base-url"),
        "landing_page_url": request.config.getoption("--landing-page-url"),
        "fresh_session_per_scenario": not request.config.getoption("--no-fresh-session"),
        "llm_provider": request.config.getoption("--llm-provider"),
        "screenshot_on_failure": True,
        "report_dir": "test_reports",
        "max_retries": 3,
        "selector_timeout": 30000,
    }


@pytest.fixture(scope="session")
def has_api_keys() -> Dict[str, bool]:
    """Check which API keys are available."""
    return {
        "copilot": True,  # Copilot mode never needs an API key
        "anthropic": bool(os.getenv("ANTHROPIC_API_KEY")),
        "groq": bool(os.getenv("GROQ_API_KEY")),
    }


@pytest.fixture(scope="session")
def require_anthropic_key(has_api_keys):
    """Skip test if ANTHROPIC_API_KEY is not set."""
    if not has_api_keys["anthropic"]:
        pytest.skip("ANTHROPIC_API_KEY not set — skipping test requiring Anthropic API")


@pytest.fixture(scope="session")
def require_groq_key(has_api_keys):
    """Skip test if GROQ_API_KEY is not set."""
    if not has_api_keys["groq"]:
        pytest.skip("GROQ_API_KEY not set — skipping test requiring Groq API")


@pytest.fixture(scope="session")
def require_any_llm_key(has_api_keys):
    """Skip test if no LLM API key is set."""
    if not any(has_api_keys.values()):
        pytest.skip("No LLM API key set — skipping test requiring LLM access")


# =============================================================================
# RAG Component Fixtures
# =============================================================================

@pytest.fixture(scope="session")
def website_docs_dir(project_root) -> Path:
    """Path to website documentation / locator files."""
    docs_dir = project_root / "data" / "website_docs" / "mpr_locators"
    if not docs_dir.exists():
        pytest.skip(f"Website docs directory not found: {docs_dir}")
    return docs_dir


@pytest.fixture(scope="session")
def sample_locator_data(website_docs_dir) -> Dict[str, Any]:
    """Load a sample locator file for testing."""
    locator_files = list(website_docs_dir.glob("*.json"))
    if not locator_files:
        pytest.skip("No locator JSON files found")
    with open(locator_files[0], "r") as f:
        return json.load(f)


@pytest.fixture(scope="session")
def rag_agent(require_any_llm_key, website_docs_dir):
    """
    Session-scoped RAG WebsiteAutomationAgent.

    Reused across tests that need the agent (expensive to initialize).
    """
    from src.website_agent import WebsiteAutomationAgent

    agent = WebsiteAutomationAgent(
        website_docs_dir=str(website_docs_dir),
        vectorstore_path="website_vectorstore",
    )
    return agent


@pytest.fixture
def mock_agent():
    """A lightweight mock agent for unit tests (no API calls)."""
    mock = MagicMock()
    mock.execute_task.return_value = {
        "user_intent": "test action",
        "context": "mock context",
        "plan": {
            "steps": [
                {
                    "action": "playwright_navigate",
                    "params": {"url": "https://example.com"},
                    "description": "Navigate to test page",
                }
            ],
            "strategy": "documented_selectors",
            "explanation": "Mock plan for testing",
        },
    }
    mock.retrieve_context.return_value = "mock retrieved context"
    return mock


# =============================================================================
# MCP Executor Fixtures
# =============================================================================

@pytest.fixture
def executor_config(test_config) -> Dict[str, Any]:
    """MCP Executor configuration dictionary."""
    return {
        "headless": test_config["headless"],
        "slow_mo": test_config["slow_mo"],
        "auto_screenshot": False,
        "max_retries": test_config["max_retries"],
        "selector_timeout": test_config["selector_timeout"],
        "verify_selectors": True,
    }


@pytest.fixture
def mock_executor():
    """A mock MCPExecutor that simulates all browser actions."""
    from mcp_executor import MCPExecutor

    executor = MCPExecutor(headless=True, slow_mo=0, verify_selectors=False)

    # Patch all MCP methods to return simulated results
    executor._mcp_navigate = MagicMock(return_value={"status": "simulated", "url": "https://example.com"})
    executor._mcp_click = MagicMock(return_value={"status": "simulated", "action": "click"})
    executor._mcp_fill = MagicMock(return_value={"status": "simulated", "action": "fill"})
    executor._mcp_select = MagicMock(return_value={"status": "simulated", "action": "select"})
    executor._mcp_get_html = MagicMock(return_value="<html><body>Mock HTML</body></html>")
    executor._mcp_get_text = MagicMock(return_value="Mock page text")
    executor._mcp_screenshot = MagicMock(return_value={"status": "simulated"})
    executor._mcp_evaluate = MagicMock(return_value={"result": True})
    executor._mcp_press_key = MagicMock(return_value={"status": "simulated"})
    executor._mcp_hover = MagicMock(return_value={"status": "simulated"})
    executor.close = MagicMock()

    return executor


# =============================================================================
# Test Data Fixtures
# =============================================================================

@pytest.fixture
def sample_plan() -> Dict[str, Any]:
    """A sample automation plan for testing the executor."""
    return {
        "steps": [
            {
                "action": "playwright_navigate",
                "params": {"url": "https://www.myperfectresume.com/build-resume"},
                "description": "Navigate to resume builder",
            },
            {
                "action": "playwright_fill",
                "params": {"selector": "input#textFNAM", "value": "John"},
                "description": "Fill first name",
            },
            {
                "action": "playwright_fill",
                "params": {"selector": "input#textLNAM", "value": "Doe"},
                "description": "Fill last name",
            },
            {
                "action": "playwright_click",
                "params": {"selector": "button.btn-next"},
                "description": "Click Next button",
            },
        ],
        "strategy": "documented_selectors",
        "explanation": "Fill contact info and proceed",
    }


@pytest.fixture
def sample_scenario() -> Dict[str, Any]:
    """A sample test scenario for the ScenarioRunner."""
    return {
        "name": "Contact Info Smoke Test",
        "description": "Verify basic contact info entry works",
        "setup": {
            "url": "https://www.myperfectresume.com",
            "commands": [
                "Navigate to the resume builder contact info section"
            ],
        },
        "steps": [
            {
                "name": "Fill Name Fields",
                "command": "Fill in first name as Test and last name as User",
                "validations": [
                    {"type": "element_exists", "selector": "input#textFNAM"},
                ],
            },
        ],
    }


@pytest.fixture
def tmp_report_dir(tmp_path) -> Path:
    """Temporary directory for test reports."""
    report_dir = tmp_path / "test_reports"
    report_dir.mkdir()
    return report_dir


@pytest.fixture
def sample_test_scenarios_file(tmp_path, sample_scenario) -> Path:
    """Create a temporary test scenarios JSON file."""
    scenarios_file = tmp_path / "test_scenarios.json"
    scenarios_file.write_text(json.dumps({"scenarios": [sample_scenario]}, indent=2))
    return scenarios_file


# =============================================================================
# Report & Cleanup Fixtures
# =============================================================================

@pytest.fixture(autouse=True)
def _log_test_name(request):
    """Log the name of each test for easier debugging."""
    logger.info(f"▶ Running: {request.node.nodeid}")
    yield
    logger.info(f"◀ Finished: {request.node.nodeid}")
