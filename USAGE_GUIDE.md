# Usage Guide: RAG + Playwright MCP Automation

## Overview

This setup combines RAG (Retrieval-Augmented Generation) with Playwright MCP for intelligent browser automation of the resume builder website.

## How It Works

```
Natural Language Scenario
         ↓
RAG Retrieves Website Docs (locators, navigation)
         ↓
LLM Generates Playwright Plan
         ↓
MCP Executor Runs Browser Automation
         ↓
Actual Browser Actions
```

## Quick Start

### 1. Run the End-to-End Demo

```bash
# Run predefined scenarios
python demo_e2e_automation.py

# Run custom scenario
python demo_e2e_automation.py custom
```

### 2. Direct Command Execution

```bash
# Execute a single command
python mcp_executor.py "Fill in contact information with name John Doe"
```

### 3. Python Script Usage

```python
from src.website_agent import WebsiteAutomationAgent
from mcp_executor import MCPExecutor

# Initialize
agent = WebsiteAutomationAgent(
    website_docs_dir="data/website_docs/mpr_locators"
)

# Generate plan from natural language
result = agent.execute_task(
    "Fill in first name as John and last name as Doe"
)

# Execute with Playwright MCP
executor = MCPExecutor(headless=False, slow_mo=500)
execution_result = executor.execute_plan(result['plan'])
executor.close()

print(f"Success: {execution_result['successful']} steps")
```

## Available Features

### MCPExecutor Capabilities

The enhanced MCP executor now supports:

- **Navigation**: `playwright_navigate(url)`
- **Clicking**: `playwright_click(selector)`
- **Form Filling**: `playwright_fill(selector, value)`
- **Dropdowns**: `playwright_select(selector, value)`
- **Screenshots**: `playwright_screenshot(name)`
- **HTML Extraction**: `playwright_get_visible_html()`
- **Text Extraction**: `playwright_get_visible_text()`
- **JavaScript Execution**: `playwright_evaluate(script)`
- **Keyboard**: `playwright_press_key(key)`
- **Hover**: `playwright_hover(selector)`
- **Navigation**: `playwright_go_back()`, `playwright_go_forward()`

### Auto-Screenshot Mode

```python
executor = MCPExecutor(
    headless=False,
    slow_mo=500,
    auto_screenshot=True  # Takes screenshot after each step
)
```

### Console Logs

```python
# Get browser console logs
logs = executor.get_console_logs(log_type="error")
```

## Example Scenarios

### Contact Information

```python
scenario = {
    "name": "Contact Info Entry",
    "commands": [
        "Fill in first name as John and last name as Doe",
        "Enter email address john.doe@example.com",
        "Add phone number 555-123-4567"
    ]
}
```

### Work Experience

```python
scenario = {
    "name": "Work History",
    "commands": [
        "Add job title as Software Engineer",
        "Enter company name as Google",
        "Set employment dates from January 2020 to Present"
    ]
}
```

### Education

```python
scenario = {
    "name": "Education Entry",
    "commands": [
        "Enter school name as Stanford University",
        "Select degree type as Bachelor's",
        "Add graduation year as 2019"
    ]
}
```

## Architecture Components

### 1. Website Documentation (`data/website_docs/mpr_locators/`)

Contains JSON files with:
- Page descriptions
- CSS selectors and XPaths
- Button mappings
- Form field definitions
- Keywords for RAG retrieval

Example structure:
```json
{
  "page_name": "Contact Info",
  "url": "/build-resume/section/cntc",
  "description": "Contact information form",
  "keywords": ["contact", "email", "phone"],
  "buttons": {
    "nextButton": "button.btn-next",
    "firstNameInput": "input#textFNAM"
  }
}
```

### 2. WebsiteAutomationAgent (`src/website_agent.py`)

- Uses FAISS vector store for semantic search
- Retrieves relevant documentation based on user intent
- Generates Playwright MCP execution plans using LLM

### 3. MCPExecutor (`mcp_executor.py`)

- Executes generated plans
- Calls actual Playwright MCP tools
- Handles errors and retries
- Provides execution summaries

### 4. Demo Script (`demo_e2e_automation.py`)

- Complete workflow demonstration
- Predefined scenarios
- Custom scenario support
- Detailed execution tracking

## MCP Tools Detection

The executor automatically detects if Playwright MCP tools are available:

- **MCP Available**: Executes actual browser automation
- **MCP Not Available**: Runs in simulation mode (useful for testing plan generation)

## Tips for Writing Scenarios

### Good Scenarios

✅ "Fill in first name as John and last name as Doe"
✅ "Enter email address john.doe@example.com"
✅ "Add job title as Senior Software Engineer at Google"
✅ "Select Bachelor's degree in Computer Science"

### Less Effective

❌ "Fill out the form" (too vague)
❌ "Do everything" (no specific actions)
❌ "Make it work" (unclear intent)

### Best Practices

1. **Be specific**: Include exact values and field names
2. **One action per command**: Don't combine multiple operations
3. **Use natural language**: Write as you would instruct a person
4. **Reference page context**: Mention the page or section when relevant

## Troubleshooting

### Plan Generation Issues

If the agent generates empty plans:
1. Check if vector store is built (`website_vectorstore/` exists)
2. Verify GROQ_API_KEY in `.env`
3. Ensure documentation files exist in `data/website_docs/mpr_locators/`

### MCP Execution Issues

If MCP tools fail:
1. Verify Playwright MCP server is running
2. Check browser hasn't closed unexpectedly
3. Validate selectors in documentation files
4. Review console logs with `executor.get_console_logs()`

### Performance Tips

- Use `slow_mo` parameter for debugging (500-1000ms)
- Enable `auto_screenshot` to capture each step
- Set `headless=False` to watch execution
- Increase RAG `top_k` if retrieval seems insufficient

## Environment Variables

Required in `.env`:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Optional:
```env
OPENAI_API_KEY=your_openai_key  # Alternative to GROQ
```

## Next Steps

See the **Scenario Runner** (coming in Option 3) for:
- Complex multi-page workflows
- Data-driven test scenarios
- Validation and assertions
- Detailed reporting
