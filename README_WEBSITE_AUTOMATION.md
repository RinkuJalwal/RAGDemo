# RAG-Powered Website Automation with Playwright MCP

This project combines **Retrieval-Augmented Generation (RAG)** with **Playwright MCP** to enable intelligent browser automation based on natural language commands and website documentation.

## 🎯 What It Does

Instead of writing Playwright scripts manually, you can:
1. **Document your website** (pages, forms, selectors, workflows)
2. **Use natural language** to command the automation
3. **Let RAG find relevant docs** and generate Playwright actions
4. **Execute via Playwright MCP** for browser automation

## 🏗️ Architecture

```
User Natural Language Command
         ↓
    RAG Retrieval (finds relevant website docs)
         ↓
    LLM Planning (generates Playwright MCP steps)
         ↓
    Playwright MCP Execution (browser automation)
```

## 📁 Project Structure

```
RAG-Tutorials-main/
├── src/
│   ├── website_agent.py          # Main RAG + Playwright MCP integration
│   ├── vectorstore.py             # FAISS vector storage
│   ├── data_loader.py             # Document loading utilities
│   ├── embedding.py               # Embedding pipeline
│   └── search.py                  # RAG search
├── data/
│   └── website_docs/              # Your website documentation
│       ├── personal-info-page.json
│       ├── work-experience-page.json
│       ├── education-page.json
│       ├── skills-page.json
│       ├── review-download-page.json
│       └── complete-workflow.md
├── demo_website_automation.py     # Demo & testing script
└── README_WEBSITE_AUTOMATION.md   # This file
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd RAG-Tutorials-main
pip install -r requirements.txt
pip install playwright
playwright install chromium
```

### 2. Set Up Environment

Create `.env` file with your API keys:
```env
GROQ_API_KEY=your_groq_api_key_here
# or use OPENAI_API_KEY if using OpenAI
```

### 3. Add Your Website Documentation

Place your website documentation in `data/website_docs/`:
- JSON files for structured page data
- Markdown files for workflows
- Text files for additional context

See example files in the folder for reference.

### 4. Run Demo

```bash
# Interactive menu
python demo_website_automation.py

# Run specific demo
python demo_website_automation.py basic
python demo_website_automation.py complex
python demo_website_automation.py all
```

## 📖 How to Document Your Website

### Option 1: Structured JSON (Recommended)

Create JSON files for each page:

```json
{
  "page_name": "Login Page",
  "url_pattern": "/login",
  "description": "User authentication page",
  "keywords": ["login", "sign in", "authentication"],
  "form_fields": {
    "username": {
      "selector": "#username",
      "type": "input",
      "required": true
    },
    "password": {
      "selector": "#password",
      "type": "password",
      "required": true
    }
  },
  "buttons": {
    "submit": {
      "selector": "button[type='submit']",
      "text": "Login"
    }
  }
}
```

### Option 2: Markdown Documentation

Create markdown files describing workflows:

```markdown
# Login Workflow

1. Navigate to /login
2. Enter username in #username field
3. Enter password in #password field
4. Click submit button
5. Wait for redirect to dashboard
```

### Option 3: Mixed Approach

Combine JSON for selectors and Markdown for workflows.

## 💻 Usage Examples

### Basic Usage

```python
from src.website_agent import WebsiteAutomationAgent

# Initialize
agent = WebsiteAutomationAgent(
    website_docs_dir="data/website_docs",
    vectorstore_path="website_vectorstore"
)

# Execute natural language command
result = agent.execute_task(
    "Fill in my name as John Smith on the personal info page"
)

# Get the execution plan
plan = result['plan']
print(plan)
```

### Complex Workflow

```python
# Multi-step resume building
steps = [
    "Navigate to the resume builder",
    "Fill personal info: Name is Jane Doe, email jane@email.com",
    "Add work experience at Google as Software Engineer",
    "Add education: BS in Computer Science from MIT",
    "Download resume as PDF"
]

for step in steps:
    result = agent.execute_task(step)
    # Execute using Playwright MCP tools
    execute_playwright_plan(result['plan'])
```

## 🔧 Integration with Playwright MCP

The agent generates plans compatible with Playwright MCP. To execute:

### Generated Plan Format

```json
{
  "steps": [
    {
      "action": "playwright_navigate",
      "params": {"url": "https://example.com/login"},
      "description": "Navigate to login page"
    },
    {
      "action": "playwright_fill",
      "params": {"selector": "#username", "value": "john@email.com"},
      "description": "Enter username"
    },
    {
      "action": "playwright_click",
      "params": {"selector": "button[type='submit']"},
      "description": "Click login button"
    }
  ]
}
```

### Execution with MCP Tools

```python
# Assuming you have MCP tools available
for step in plan['steps']:
    action = step['action']
    params = step['params']
    
    if action == 'playwright_navigate':
        mcp_playwright_playwright_navigate(url=params['url'])
    elif action == 'playwright_fill':
        mcp_playwright_playwright_fill(
            selector=params['selector'],
            value=params['value']
        )
    elif action == 'playwright_click':
        mcp_playwright_playwright_click(selector=params['selector'])
    # ... handle other actions
```

## 🎨 Hybrid Approach: Documented + Dynamic

The system intelligently chooses between:

1. **Documented Selectors** (when available in docs)
   - Fast and reliable
   - Uses known selectors from your documentation

2. **Dynamic Discovery** (when selectors unknown)
   - Fetches page HTML using `playwright_get_visible_html`
   - LLM analyzes HTML to find elements
   - Generates selectors on-the-fly

## 🔄 Updating Documentation

When you update your website docs:

```python
agent.refresh_vectorstore()
```

This rebuilds the vector index with latest documentation.

## 📊 What Makes This Powerful

1. **Natural Language Interface**: No need to write Playwright code
2. **Context-Aware**: Understands website structure from docs
3. **Flexible**: Works with both documented and undocumented elements
4. **Maintainable**: Update docs, not code, when UI changes
5. **Intelligent**: LLM decides best automation approach

## 🎯 Use Cases

- **Automated Testing**: Generate test scripts from natural language
- **Web Scraping**: Extract data with simple commands
- **Form Filling**: Automate repetitive form submissions
- **UI Interaction**: Test complex user workflows
- **Data Entry**: Bulk data entry from structured sources

## 🛠️ Customization

### Use Different LLM

```python
agent = WebsiteAutomationAgent(
    llm_model="gpt-4",  # or any supported model
)
```

### Use Different Embedding Model

```python
agent = WebsiteAutomationAgent(
    embedding_model="all-mpnet-base-v2"
)
```

### Custom Documentation Location

```python
agent = WebsiteAutomationAgent(
    website_docs_dir="/path/to/your/docs"
)
```

## 📝 Best Practices

1. **Document Critical Paths**: Focus on common workflows first
2. **Use Semantic Selectors**: Prefer `data-testid` over fragile selectors
3. **Include Context**: Add descriptions and keywords for better RAG retrieval
4. **Test Incrementally**: Start with simple commands, build up complexity
5. **Version Control Docs**: Treat documentation like code

## 🐛 Troubleshooting

**RAG Not Finding Docs**:
- Check documentation is in correct folder
- Ensure files are valid JSON/Markdown
- Add more keywords to improve matching
- Increase `top_k` parameter

**LLM Generating Wrong Plan**:
- Improve documentation clarity
- Add more examples in docs
- Lower LLM temperature (default: 0.1)
- Provide more context in command

**Selectors Not Working**:
- Update documentation with current selectors
- Use `playwright_get_visible_html` to inspect page
- Test selectors manually in browser DevTools

## 🤝 Contributing

To add support for your website:

1. Create documentation files in `data/website_docs/`
2. Test with demo script
3. Refine documentation based on results
4. Share templates with team

## 📚 References

- [Playwright Documentation](https://playwright.dev/)
- [Model Context Protocol (MCP)](https://modelcontextprotocol.io/)
- [LangChain RAG Tutorial](https://python.langchain.com/docs/use_cases/question_answering/)
- [FAISS Vector Store](https://github.com/facebookresearch/faiss)

## 🎉 Examples in Action

See `demo_website_automation.py` for complete working examples of:
- Basic commands
- Complex multi-step workflows
- Context retrieval visualization
- Hybrid documented/dynamic approach
- Interactive testing mode

---

**Made with ❤️ using RAG + Playwright MCP**
