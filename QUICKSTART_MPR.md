# Quick Start: Using MPR Locators with RAG System

## What Was Done
✅ Removed 107 exact duplicate locators  
✅ Split 5,192 locators into 13 page-wise JSON files  
✅ Created scripts for management and testing  

## Files Created

### 1. Locator Files
📁 `data/website_docs/mpr_locators/` - 13 JSON files organized by page

### 2. Scripts
- `split_locators.py` - Converts .properties to JSON files
- `test_mpr_integration.py` - Tests RAG integration
- `manage_mpr_locators.py` - Copy/remove locators helper

### 3. Documentation
- `MPR_LOCATORS_SPLIT_SUMMARY.md` - Detailed summary
- `QUICKSTART_MPR.md` - This file

## How to Use

### Option A: Use MPR Locators Only
```python
from src.website_agent import WebsiteAutomationAgent

agent = WebsiteAutomationAgent(
    website_docs_dir="data/website_docs/mpr_locators",
    vectorstore_path="website_vectorstore"
)

# Execute automation tasks
result = agent.execute_task("Fill in first name and last name")
```

### Option B: Combine with Existing Docs
```bash
py manage_mpr_locators.py
# Choose option 1 to copy MPR locators to main directory
```

Then use normally:
```python
agent = WebsiteAutomationAgent()  # Uses default data/website_docs
```

## Test the Integration
```bash
py test_mpr_integration.py
```

## Example Usage

```python
from src.website_agent import WebsiteAutomationAgent

# Initialize
agent = WebsiteAutomationAgent(
    website_docs_dir="data/website_docs/mpr_locators"
)

# Example commands
commands = [
    "Fill in my email address",
    "Select a professional template",
    "Add my job title as Software Engineer",
    "Enter my education details",
    "Click the next button"
]

for cmd in commands:
    result = agent.execute_task(cmd)
    plan = result['plan']
    print(f"Generated {len(plan['steps'])} steps for: {cmd}")
```

## File Organization

```
13 JSON Files by Page:
├── landing_page-locators.json (1,475 locators)
├── choose_template-locators.json (1,254 locators)
├── mobile-locators.json (772 locators)
├── work_history-locators.json (605 locators)
├── finalize-locators.json (251 locators)
├── personal_info-locators.json (246 locators)
├── education-locators.json (165 locators)
├── skills-locators.json (115 locators)
├── summary-locators.json (106 locators)
├── enhance_ai-locators.json (73 locators)
├── authentication-locators.json (67 locators)
├── select_country-locators.json (46 locators)
└── miscellaneous-locators.json (17 locators)
```

## Key Benefits

✅ **Duplicate locators resolved** - Same names can exist in different page files  
✅ **Better RAG retrieval** - Page context improves accuracy  
✅ **Easier maintenance** - Work on pages independently  
✅ **Playwright ready** - Generate automation scripts from natural language  

## Next Steps

1. **Test the integration**: Run `py test_mpr_integration.py`
2. **Try automation**: Use the WebsiteAutomationAgent with natural language commands
3. **Review duplicates**: Check the 48 remaining duplicate names with different values
4. **Add workflows**: Create markdown files describing user journeys

## Troubleshooting

### Vectorstore not rebuilding?
```bash
# Delete existing vectorstore
Remove-Item -Recurse -Force website_vectorstore
# Then run your script again
```

### Need to switch between setups?
```bash
py manage_mpr_locators.py
# Choose option 1, 2, or 3 based on your needs
```

### Want to re-split the properties file?
```bash
py split_locators.py
```

## Support

See `MPR_LOCATORS_SPLIT_SUMMARY.md` for complete documentation.
