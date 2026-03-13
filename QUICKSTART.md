# Quick Start Guide: RAG + Playwright MCP Website Automation

## 🚀 Get Started in 5 Minutes

### Step 1: Install Dependencies (1 min)

```bash
cd RAG-Tutorials-main
pip install -r requirements.txt
pip install playwright
playwright install chromium
```

### Step 2: Set Up API Key (30 seconds)

Create `.env` file:
```env
GROQ_API_KEY=your_key_here
```

Get free API key from: https://console.groq.com/

### Step 3: Run Demo (30 seconds)

```bash
python demo_website_automation.py
```

Select option `3` to see how RAG retrieves relevant documentation.

### Step 4: Try Your First Command (1 min)

```python
from src.website_agent import WebsiteAutomationAgent

agent = WebsiteAutomationAgent()
result = agent.execute_task("Fill in my personal information")
print(result['plan'])
```

### Step 5: Add Your Website Docs (2 min)

Create `data/website_docs/my-page.json`:
```json
{
  "page_name": "My Page",
  "description": "Description of what this page does",
  "keywords": ["relevant", "keywords"],
  "form_fields": {
    "field_name": {
      "selector": "#myField",
      "type": "input",
      "required": true
    }
  }
}
```

Refresh the knowledge base:
```python
agent.refresh_vectorstore()
```

---

## ✅ What You Just Built

You now have an AI agent that:
- ✅ Understands your website from documentation
- ✅ Takes natural language commands
- ✅ Generates Playwright automation plans
- ✅ Can be integrated with Playwright MCP for execution

## 🎯 Next Steps

1. **Document Your Website**: Add JSON files for your pages
2. **Test Commands**: Use interactive mode to test
3. **Integrate MCP**: Update `mcp_executor.py` with real MCP calls
4. **Automate Workflows**: Chain multiple commands together

## 📖 Key Files

- `src/website_agent.py` - Main RAG + Playwright integration
- `demo_website_automation.py` - Demos and examples
- `mcp_executor.py` - MCP execution helper
- `data/website_docs/` - Your website documentation
- `README_WEBSITE_AUTOMATION.md` - Full documentation

## 💡 Example Commands

```python
# Personal info
agent.execute_task("Fill my name as John Smith")
agent.execute_task("Enter my email address")

# Work experience
agent.execute_task("Add work experience at Google")
agent.execute_task("Add job title as Software Engineer")

# Education
agent.execute_task("Add my Bachelor's degree from MIT")

# Complex workflows
agent.execute_task("Fill out the complete personal information form and go to next page")
```

## 🐛 Troubleshooting

**No context retrieved?**
→ Add more keywords to your documentation

**Plan looks wrong?**
→ Improve documentation descriptions

**Need help?**
→ Check `README_WEBSITE_AUTOMATION.md`

---

**Ready to automate? Run the demo now!**

```bash
python demo_website_automation.py
```
