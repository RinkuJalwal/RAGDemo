# Scenario Runner Documentation

## Overview

The **Scenario Runner** is a comprehensive test automation framework that combines RAG-powered intelligence with Playwright MCP for automated browser testing of the resume builder website.

## Features

✅ **Multi-Step Workflows** - Execute complex test scenarios with multiple steps  
✅ **Validations & Assertions** - Verify expected outcomes with built-in assertions  
✅ **Data-Driven Testing** - Run same scenario with different test data  
✅ **Detailed Reporting** - Generate HTML, JSON, and CSV reports  
✅ **Screenshot on Failure** - Automatically capture screenshots when tests fail  
✅ **Setup & Teardown** - Configure test prerequisites and cleanup  
✅ **Console Log Validation** - Check for JavaScript errors  
✅ **Flexible Configuration** - Control headless mode, speed, and more  

## Quick Start

### 1. Command Line Usage

```bash
# Run scenarios from JSON file
python scenario_runner.py test_scenarios.json

# Run with options
python scenario_runner.py test_scenarios.json --headless --slow 500

# Run simple test
python scenario_runner.py test_scenarios_simple.json
```

### 2. Python Script Usage

```python
from scenario_runner import ScenarioRunner

# Create runner
runner = ScenarioRunner(
    headless=False,
    slow_mo=500,
    screenshot_on_failure=True
)

# Load scenarios from file
runner.load_scenarios_from_file("test_scenarios.json")

# Run all scenarios
results = runner.run_all()

# Check results
print(f"Passed: {results['passed']}/{results['total']}")

# Cleanup
runner.cleanup()
```

## Scenario Structure

### Complete Scenario Format

```json
{
  "name": "Scenario Name",
  "description": "What this scenario tests",
  "setup": {
    "url": "https://example.com/start",
    "commands": [
      "Initial setup command 1",
      "Initial setup command 2"
    ]
  },
  "steps": [
    {
      "name": "Step Name",
      "command": "Natural language command",
      "validations": [
        {
          "type": "element_exists",
          "selector": "css-selector"
        },
        {
          "type": "text_contains",
          "text": "expected text"
        }
      ]
    }
  ],
  "teardown": {
    "commands": [
      "Cleanup command 1"
    ]
  }
}
```

### Minimal Scenario

```json
{
  "name": "Simple Test",
  "steps": [
    {
      "name": "Do Something",
      "command": "Fill in the form with test data"
    }
  ]
}
```

## Validation Types

### 1. Element Exists

Check if an element exists on the page:

```json
{
  "type": "element_exists",
  "selector": "input#email"
}
```

### 2. Text Contains

Verify page contains specific text:

```json
{
  "type": "text_contains",
  "text": "Welcome to the page"
}
```

### 3. URL Matches

Check if URL contains a pattern:

```json
{
  "type": "url_matches",
  "pattern": "/dashboard"
}
```

### 4. Console No Errors

Verify no JavaScript console errors:

```json
{
  "type": "console_no_errors"
}
```

## Examples

### Example 1: Basic Contact Form

```json
{
  "name": "Contact Form Test",
  "setup": {
    "url": "https://resume-builder.com/contact"
  },
  "steps": [
    {
      "name": "Fill Name",
      "command": "Enter first name as John and last name as Doe",
      "validations": [
        {
          "type": "element_exists",
          "selector": "input#firstName"
        }
      ]
    },
    {
      "name": "Submit Form",
      "command": "Click the submit button",
      "validations": [
        {
          "type": "text_contains",
          "text": "success"
        }
      ]
    }
  ]
}
```

### Example 2: Multi-Page Flow

```json
{
  "name": "Complete Resume Creation",
  "steps": [
    {
      "name": "Contact Info",
      "command": "Fill contact information",
      "validations": [{"type": "console_no_errors"}]
    },
    {
      "name": "Work Experience",
      "command": "Add work experience at Google",
      "validations": [
        {"type": "url_matches", "pattern": "work"},
        {"type": "text_contains", "text": "Google"}
      ]
    },
    {
      "name": "Education",
      "command": "Add education from Stanford",
      "validations": [{"type": "console_no_errors"}]
    }
  ]
}
```

### Example 3: Data-Driven Test

```python
from scenario_runner import ScenarioRunner

runner = ScenarioRunner()

# Test data
users = [
    {"name": "Alice", "email": "alice@test.com"},
    {"name": "Bob", "email": "bob@test.com"}
]

# Generate scenarios
for user in users:
    scenario = {
        "name": f"Test for {user['name']}",
        "steps": [{
            "name": "Fill Form",
            "command": f"Enter name as {user['name']} and email as {user['email']}"
        }]
    }
    runner.add_scenario(scenario)

# Run all
results = runner.run_all()
```

## Command Line Options

```bash
python scenario_runner.py <scenario_file.json> [options]

Options:
  --headless              Run browser in headless mode
  --slow MILLISECONDS     Slow down operations (default: 300)
  --no-screenshot         Disable failure screenshots
  --report-dir DIR        Custom report directory (default: test_reports)
```

### Examples:

```bash
# Visible browser, normal speed
python scenario_runner.py test_scenarios.json

# Headless mode, faster execution
python scenario_runner.py test_scenarios.json --headless --slow 100

# Custom report location
python scenario_runner.py test_scenarios.json --report-dir my_reports
```

## Reports

The runner generates three types of reports:

### 1. HTML Report

Visual, interactive report with:
- Summary metrics (total, passed, failed, success rate)
- Scenario details with color-coded status
- Step-by-step execution log
- Validation results
- Error messages

Located: `test_reports/test_report_TIMESTAMP.html`

### 2. JSON Report

Machine-readable full execution data:
- Complete scenario results
- All step details
- Validation outcomes
- Execution timestamps
- Error traces

Located: `test_reports/test_report_TIMESTAMP.json`

### 3. CSV Summary

Quick overview in spreadsheet format:
- Scenario name and status
- Step counts (total, passed, failed)
- Validation and error counts

Located: `test_reports/test_summary_TIMESTAMP.csv`

## Advanced Features

### Custom Validations

Create custom validation logic:

```python
from scenario_runner import TestAssertion, ScenarioRunner

# Custom assertion
def custom_check(executor):
    # Your validation logic
    html = executor._mcp_get_html()
    result = "expected_class" in html
    
    return {
        'passed': result,
        'assertion': 'custom_check',
        'message': f"Custom validation {'passed' if result else 'failed'}"
    }

# Use in scenario
runner = ScenarioRunner()
# ... add custom validation logic to TestAssertion class
```

### Screenshot Management

```python
runner = ScenarioRunner(
    screenshot_on_failure=True,  # Auto-screenshot on failures
    report_dir="my_screenshots"   # Custom directory
)
```

Screenshots are saved with format:
`failure_<scenario_name>_<step_number>_<timestamp>.png`

### Performance Metrics

Each test run includes:
- Total duration
- Per-scenario timing (in JSON report)
- Step execution times

### Continue on Failure

```python
# Stop on first failure
results = runner.run_all(continue_on_failure=False)

# Continue all scenarios regardless of failures (default)
results = runner.run_all(continue_on_failure=True)
```

## Best Practices

### 1. Scenario Design

✅ **Do:**
- Keep scenarios focused on one feature/flow
- Use descriptive names for scenarios and steps
- Add validations to verify expected outcomes
- Use setup/teardown for prerequisites

❌ **Don't:**
- Create overly long scenarios (split them up)
- Mix unrelated functionality in one scenario
- Skip validations (they catch regressions)
- Hardcode environment-specific data

### 2. Command Writing

✅ **Good Commands:**
```json
"Fill in first name as John and last name as Doe"
"Add job title as Software Engineer at Google"
"Click the submit button and wait for confirmation"
```

❌ **Bad Commands:**
```json
"Do the thing"
"Fill out everything"
"Make it work"
```

### 3. Validation Strategy

Use multiple validation types for robustness:

```json
"validations": [
  {"type": "url_matches", "pattern": "success"},
  {"type": "text_contains", "text": "Thank you"},
  {"type": "console_no_errors"}
]
```

### 4. Test Organization

Organize scenarios by feature:

```
test_scenarios/
├── contact_info_tests.json
├── work_experience_tests.json
├── education_tests.json
└── full_flow_tests.json
```

### 5. Error Handling

Check reports for:
- Failed validations
- JavaScript console errors
- Timeout issues
- Selector problems

## Troubleshooting

### Common Issues

**Problem:** Scenarios fail with "element not found"

**Solution:**
- Verify selectors in documentation files
- Add wait commands before interactions
- Increase `slow_mo` parameter
- Check if page loaded completely

**Problem:** Validations always pass/fail

**Solution:**
- Verify validation type is correct
- Check selector/text patterns
- Review HTML in failure screenshots
- Test validations individually

**Problem:** No reports generated

**Solution:**
- Ensure `report_dir` exists and is writable
- Check for exceptions in console output
- Verify disk space available

**Problem:** Tests are too slow

**Solution:**
- Reduce `slow_mo` value
- Use headless mode (`--headless`)
- Remove unnecessary wait commands
- Run in parallel (future feature)

## Integration with CI/CD

### Example: GitHub Actions

```yaml
name: Resume Builder Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.9
      
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          playwright install chromium
      
      - name: Run tests
        run: python scenario_runner.py test_scenarios.json --headless
      
      - name: Upload reports
        if: always()
        uses: actions/upload-artifact@v2
        with:
          name: test-reports
          path: test_reports/
```

## API Reference

### ScenarioRunner Class

```python
class ScenarioRunner:
    def __init__(
        self,
        headless: bool = False,
        slow_mo: int = 300,
        screenshot_on_failure: bool = True,
        report_dir: str = "test_reports"
    )
```

**Methods:**

- `load_scenarios_from_file(filepath: str)` - Load scenarios from JSON
- `add_scenario(scenario: dict)` - Add scenario programmatically
- `run_all(continue_on_failure: bool = True)` - Run all scenarios
- `run_scenario(scenario: dict)` - Run single scenario
- `cleanup()` - Clean up resources

### TestAssertion Class

Static methods for validations:

- `element_exists(selector: str, executor: MCPExecutor)`
- `text_contains(text: str, executor: MCPExecutor)`
- `url_matches(pattern: str, current_url: str)`
- `console_no_errors(executor: MCPExecutor)`

## Examples Repository

See `example_scenarios.py` for complete working examples:

1. Basic usage
2. Data-driven testing
3. Custom validations
4. Setup and teardown
5. JSON file loading
6. Multi-page integration tests

Run examples:
```bash
python example_scenarios.py
```

## Support & Feedback

For issues, feature requests, or questions:
1. Check the troubleshooting section
2. Review example scenarios
3. Consult USAGE_GUIDE.md
4. Check test reports for detailed error information
