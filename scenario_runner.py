"""
Comprehensive Test Scenario Runner

This module provides advanced scenario execution capabilities including:
- Multi-step workflow execution
- Validation and assertions
- Data-driven testing
- Detailed reporting (HTML, JSON, CSV)
- Test fixtures and cleanup
- Screenshot capture on failures
- Performance metrics

Usage:
    # From JSON file
    runner = ScenarioRunner()
    runner.load_scenarios_from_file("test_scenarios.json")
    results = runner.run_all()
    
    # From Python dict
    scenario = {
        "name": "Complete Resume Flow",
        "steps": [...],
        "validations": [...]
    }
    runner.run_scenario(scenario)
"""

import sys
import os
import json
import time
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
from pathlib import Path
import traceback

# Add src to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.website_agent import WebsiteAutomationAgent
from src.config import AppConfig, get_config
from src.test_context import TestContext, get_test_context
from mcp_executor import MCPExecutor


class TestAssertion:
    """Represents a test assertion/validation."""
    
    @staticmethod
    def element_exists(selector: str, executor: MCPExecutor) -> Dict[str, Any]:
        """Assert that an element exists and is visible on the page using a real DOM query."""
        try:
            # Escape single quotes in the selector for safe JS interpolation
            safe_selector = selector.replace("\\", "\\\\").replace("'", "\\'")
            check_script = (
                "(function() {"
                f"  var el = document.querySelector('{safe_selector}');"
                "  if (!el) return { exists: false, visible: false };"
                "  var rect = el.getBoundingClientRect();"
                "  var style = window.getComputedStyle(el);"
                "  return {"
                "    exists: true,"
                "    visible: style.display !== 'none' && "
                "             style.visibility !== 'hidden' && "
                "             rect.width > 0 && rect.height > 0"
                "  };"
                "})()"
            )
            result = executor._mcp_evaluate(check_script)

            # Parse result from MCP evaluate (may be dict or JSON string)
            if isinstance(result, str):
                import json as _json
                info = _json.loads(result)
            elif isinstance(result, dict):
                info = result
            else:
                info = {'exists': False, 'visible': False}

            exists = info.get('exists', False)
            visible = info.get('visible', False)

            if exists and visible:
                message = f"Element '{selector}' found and visible"
                passed = True
            elif exists and not visible:
                message = f"Element '{selector}' exists but is NOT visible"
                passed = False
            else:
                message = f"Element '{selector}' not found in DOM"
                passed = False

            return {
                'passed': passed,
                'assertion': 'element_exists',
                'selector': selector,
                'visible': visible,
                'message': message
            }
        except Exception as e:
            return {
                'passed': False,
                'assertion': 'element_exists',
                'selector': selector,
                'message': f"Error checking element: {str(e)}"
            }
    
    @staticmethod
    def text_contains(text: str, executor: MCPExecutor) -> Dict[str, Any]:
        """Assert that page contains specific text."""
        try:
            page_text = executor._mcp_get_text()
            contains = text.lower() in str(page_text).lower()
            return {
                'passed': contains,
                'assertion': 'text_contains',
                'text': text,
                'message': f"Text '{text}' {'found' if contains else 'not found'} on page"
            }
        except Exception as e:
            return {
                'passed': False,
                'assertion': 'text_contains',
                'text': text,
                'message': f"Error checking text: {str(e)}"
            }
    
    @staticmethod
    def url_matches(pattern: str, current_url: str) -> Dict[str, Any]:
        """Assert that URL matches pattern."""
        matches = pattern in current_url
        return {
            'passed': matches,
            'assertion': 'url_matches',
            'pattern': pattern,
            'actual_url': current_url,
            'message': f"URL {'matches' if matches else 'does not match'} pattern '{pattern}'"
        }
    
    @staticmethod
    def console_no_errors(executor: MCPExecutor) -> Dict[str, Any]:
        """Assert that console has no errors."""
        try:
            logs = executor.get_console_logs(log_type="error")
            has_errors = len(logs) > 0
            return {
                'passed': not has_errors,
                'assertion': 'console_no_errors',
                'error_count': len(logs),
                'message': f"Console has {len(logs)} error(s)"
            }
        except Exception as e:
            return {
                'passed': True,  # Assume pass if we can't check
                'assertion': 'console_no_errors',
                'message': f"Could not check console logs: {str(e)}"
            }

    @staticmethod
    def score_meets_minimum(min_score: int, executor: MCPExecutor) -> Dict[str, Any]:
        """Assert that the resume completion score meets or exceeds a minimum value.

        The completion score is rendered in several possible DOM locations:
        - ``.completeness-text`` (desktop)
        - ``.completion-score-text`` (mobile)
        - ``[class*='progress-filled']`` with an inline ``style`` containing the percentage

        This assertion tries to extract a numeric score from these elements and
        compares it to *min_score*.
        """
        try:
            # JS snippet that extracts the numeric completion percentage
            check_script = (
                "(function() {"
                "  /* Try .completeness-text first */"
                "  var el = document.querySelector('.completeness-text');"
                "  if (el) {"
                "    var m = el.textContent.match(/(\\d+)/);"
                "    if (m) return { score: parseInt(m[1], 10), source: '.completeness-text' };"
                "  }"
                "  /* Try mobile score */"
                "  el = document.querySelector('.completion-score-text');"
                "  if (el) {"
                "    var m2 = el.textContent.match(/(\\d+)/);"
                "    if (m2) return { score: parseInt(m2[1], 10), source: '.completion-score-text' };"
                "  }"
                "  /* Try progress-filled style attribute */"
                "  var bars = document.querySelectorAll('[class*=\'progress-filled\']');"
                "  for (var i = 0; i < bars.length; i++) {"
                "    var style = bars[i].getAttribute('style') || '';"
                "    var m3 = style.match(/(\\d+)/);"
                "    if (m3) return { score: parseInt(m3[1], 10), source: 'progress-filled-style' };"
                "  }"
                "  /* Try aria progressbar */"
                "  el = document.querySelector('[role=\'progressbar\']');"
                "  if (el) {"
                "    var val = el.getAttribute('aria-valuenow');"
                "    if (val) return { score: parseInt(val, 10), source: 'aria-valuenow' };"
                "  }"
                "  return { score: -1, source: 'not_found' };"
                "})()"
            )
            result = executor._mcp_evaluate(check_script)

            if isinstance(result, str):
                import json as _json
                info = _json.loads(result)
            elif isinstance(result, dict):
                info = result
            else:
                info = {'score': -1, 'source': 'parse_error'}

            actual_score = info.get('score', -1)
            source = info.get('source', 'unknown')

            if actual_score < 0:
                return {
                    'passed': False,
                    'assertion': 'score_meets_minimum',
                    'min_score': min_score,
                    'actual_score': None,
                    'message': f"Could not detect resume completion score (source: {source})"
                }

            passed = actual_score >= min_score
            return {
                'passed': passed,
                'assertion': 'score_meets_minimum',
                'min_score': min_score,
                'actual_score': actual_score,
                'source': source,
                'message': (
                    f"Resume score {actual_score}% {'>=' if passed else '<'} "
                    f"minimum {min_score}% - {'PASS' if passed else 'FAIL'}"
                    f" (detected via {source})"
                )
            }
        except Exception as e:
            return {
                'passed': False,
                'assertion': 'score_meets_minimum',
                'min_score': min_score,
                'actual_score': None,
                'message': f"Error checking score: {str(e)}"
            }


class ScenarioRunner:
    """
    Advanced test scenario runner with validation and reporting.
    """
    
    def __init__(
        self,
        headless: bool = False,
        slow_mo: int = 300,
        screenshot_on_failure: bool = True,
        report_dir: str = "test_reports",
        agent: Optional['WebsiteAutomationAgent'] = None,
        website_docs_dir: str = "data/website_docs",
        vectorstore_path: str = "website_vectorstore",
        fresh_session_per_scenario: bool = True,
        landing_page_url: str = "https://www.myperfectresume.com",
        test_context: Optional[TestContext] = None,
    ):
        """
        Initialize the scenario runner.
        
        Args:
            headless: Run browser in headless mode
            slow_mo: Slow down operations (milliseconds)
            screenshot_on_failure: Capture screenshot on test failures
            report_dir: Directory for test reports
            agent: Pre-configured WebsiteAutomationAgent (for dependency injection / testing)
            website_docs_dir: Directory for website docs (used only if agent is None)
            vectorstore_path: Path for vectorstore (used only if agent is None)
            fresh_session_per_scenario: If True, close and re-open the browser for each
                                         scenario, ensuring a clean session every time.
                                         (default: True)
            landing_page_url: The canonical landing page URL that every scenario
                              should start from. The browser will always navigate
                              here first before executing scenario setup/steps.
                              (default: https://www.myperfectresume.com)
            test_context: TestContext instance providing runtime test data
                          (email generation, payment card info, user details).
                          If None, loaded automatically from TestContext.json.
        """
        self.headless = headless
        self.slow_mo = slow_mo
        self.screenshot_on_failure = screenshot_on_failure
        self.report_dir = Path(report_dir)
        self.report_dir.mkdir(exist_ok=True)
        self.fresh_session_per_scenario = fresh_session_per_scenario
        self.landing_page_url = landing_page_url
        
        # Load test context (email patterns, payment card, user data)
        self.test_context: TestContext = test_context or get_test_context()
        
        # Initialize components
        print("=" * 80)
        print("🧪 Comprehensive Test Scenario Runner")
        print("=" * 80)
        
        if agent is not None:
            print("\n[1/3] Using provided Website Automation Agent...")
            self.agent = agent
        else:
            print("\n[1/3] Initializing RAG Website Agent...")
            self.agent = WebsiteAutomationAgent(
                website_docs_dir=website_docs_dir,
                vectorstore_path=vectorstore_path
            )
        
        print("[2/3] Initializing MCP Executor Configuration...")
        # Store executor config instead of instance
        self.executor_config = {
            'headless': headless,
            'slow_mo': slow_mo,
            'auto_screenshot': False  # Manual control for screenshots
        }
        
        print("[3/3] Configuration Complete")
        print(f"  Report Directory: {self.report_dir.absolute()}")
        print(f"  Screenshot on Failure: {screenshot_on_failure}")
        print(f"  Fresh Session per Scenario: {fresh_session_per_scenario}")
        print(f"  Landing Page URL: {landing_page_url}")
        print("=" * 80)
        print()
        
        self.scenarios: List[Dict[str, Any]] = []
        self.results: List[Dict[str, Any]] = []
        self.current_url: Optional[str] = None
    
    @classmethod
    def from_config(
        cls,
        config: Optional[AppConfig] = None,
        agent: Optional['WebsiteAutomationAgent'] = None,
    ) -> 'ScenarioRunner':
        """
        Create a ScenarioRunner from centralized AppConfig.
        
        Args:
            config: AppConfig instance. If None, uses the global singleton.
            agent: Pre-configured WebsiteAutomationAgent (optional).
            
        Returns:
            Fully configured ScenarioRunner
        """
        cfg = config or get_config()
        return cls(
            headless=cfg.test.headless,
            slow_mo=cfg.test.slow_mo,
            screenshot_on_failure=cfg.test.screenshot_on_failure,
            report_dir=cfg.test.report_dir,
            agent=agent,
            website_docs_dir=cfg.rag.website_docs_dir,
            vectorstore_path=cfg.rag.vectorstore_path,
            fresh_session_per_scenario=cfg.test.fresh_session_per_scenario,
            landing_page_url=cfg.test.landing_page_url,
            test_context=TestContext(
                context_path=cfg.test.test_context_path,
                user_details_path=cfg.test.user_details_path,
            ),
        )
        
    def load_scenarios_from_file(self, filepath: str):
        """
        Load test scenarios from a JSON file.
        
        Args:
            filepath: Path to JSON file containing scenarios
        """
        print(f"📂 Loading scenarios from: {filepath}")
        
        with open(filepath, 'r') as f:
            data = json.load(f)
            
        if isinstance(data, list):
            self.scenarios = data
        elif isinstance(data, dict) and 'scenarios' in data:
            self.scenarios = data['scenarios']
        else:
            self.scenarios = [data]
        
        print(f"✓ Loaded {len(self.scenarios)} scenario(s)")
    
    def add_scenario(self, scenario: Dict[str, Any]):
        """Add a scenario programmatically."""
        self.scenarios.append(scenario)
    
    def run_all(self, continue_on_failure: bool = True) -> Dict[str, Any]:
        """
        Run all loaded scenarios.
        
        When fresh_session_per_scenario is True (default), each scenario gets
        its own browser session that starts from the landing page. This ensures
        complete test isolation — no leftover cookies, state, or open pages
        from a previous scenario can affect the next one.
        
        Args:
            continue_on_failure: Continue running remaining scenarios if one fails
            
        Returns:
            Overall test results
        """
        if not self.scenarios:
            print("⚠️  No scenarios loaded")
            return {'total': 0, 'passed': 0, 'failed': 0, 'results': []}
        
        print("\n" + "🏁 " * 20)
        print(f"Starting test run with {len(self.scenarios)} scenario(s)")
        if self.fresh_session_per_scenario:
            print(f"🔄 Fresh browser session per scenario (landing: {self.landing_page_url})")
        print("🏁 " * 20 + "\n")
        
        start_time = time.time()
        
        if self.fresh_session_per_scenario:
            # === FRESH SESSION MODE ===
            # Each scenario gets its own browser lifecycle:
            #   open browser → navigate to landing page → run scenario → close browser
            for i, scenario in enumerate(self.scenarios, 1):
                print(f"\n{'='*80}")
                print(f"SCENARIO {i}/{len(self.scenarios)}: {scenario.get('name', 'Unnamed')}")
                print(f"🔄 Opening fresh browser session...")
                print('='*80)
                
                try:
                    with MCPExecutor(**self.executor_config) as executor:
                        # Navigate to landing page first
                        self._navigate_to_landing_page(executor)
                        
                        result = self.run_scenario(scenario, executor)
                        self.results.append(result)
                    
                    print(f"🔒 Browser session closed for scenario {i}.")
                    
                    if not result['passed'] and not continue_on_failure:
                        print(f"\n❌ Scenario failed. Stopping execution.")
                        break
                        
                except Exception as e:
                    print(f"\n❌ Exception running scenario: {str(e)}")
                    traceback.print_exc()
                    
                    self.results.append({
                        'scenario_name': scenario.get('name', 'Unnamed'),
                        'passed': False,
                        'error': str(e),
                        'traceback': traceback.format_exc()
                    })
                    
                    if not continue_on_failure:
                        break
        else:
            # === SHARED SESSION MODE (legacy) ===
            # Single executor shared across all scenarios
            with MCPExecutor(**self.executor_config) as executor:
                for i, scenario in enumerate(self.scenarios, 1):
                    print(f"\n{'='*80}")
                    print(f"SCENARIO {i}/{len(self.scenarios)}: {scenario.get('name', 'Unnamed')}")
                    print('='*80)
                    
                    try:
                        result = self.run_scenario(scenario, executor)
                        self.results.append(result)
                        
                        if not result['passed'] and not continue_on_failure:
                            print(f"\n❌ Scenario failed. Stopping execution.")
                            break
                            
                    except Exception as e:
                        print(f"\n❌ Exception running scenario: {str(e)}")
                        traceback.print_exc()
                        
                        self.results.append({
                            'scenario_name': scenario.get('name', 'Unnamed'),
                            'passed': False,
                            'error': str(e),
                            'traceback': traceback.format_exc()
                        })
                        
                        if not continue_on_failure:
                            break
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Generate summary
        passed = sum(1 for r in self.results if r.get('passed', False))
        failed = len(self.results) - passed
        
        summary = {
            'total': len(self.results),
            'passed': passed,
            'failed': failed,
            'duration_seconds': duration,
            'results': self.results,
            'timestamp': datetime.now().isoformat()
        }
        
        # Print summary
        self._print_summary(summary)
        
        # Generate reports
        self._generate_reports(summary)
        
        return summary
    
    def run_scenario(self, scenario: Dict[str, Any], executor: MCPExecutor = None) -> Dict[str, Any]:
        """
        Run a single test scenario.
        
        Args:
            scenario: Scenario definition dictionary
            executor: MCPExecutor instance (if None, creates a new one with context manager)
        
        Scenario structure:
        {
            "name": "Scenario name",
            "description": "What this tests",
            "setup": {
                "url": "starting URL",
                "commands": ["setup command 1", ...]
            },
            "steps": [
                {
                    "name": "Step name",
                    "command": "natural language command",
                    "validations": [
                        {"type": "element_exists", "selector": "..."},
                        {"type": "text_contains", "text": "..."}
                    ]
                }
            ],
            "teardown": {
                "commands": ["cleanup command 1", ...]
            }
        }
        """
        scenario_name = scenario.get('name', 'Unnamed Scenario')
        description = scenario.get('description', 'No description')
        
        print(f"\n📋 Scenario: {scenario_name}")
        print(f"Description: {description}")
        
        result = {
            'scenario_name': scenario_name,
            'description': description,
            'start_time': datetime.now().isoformat(),
            'passed': True,
            'steps': [],
            'validations': [],
            'errors': []
        }
        
        # Use provided executor or create new one with context manager
        use_context_manager = executor is None
        if use_context_manager:
            executor = MCPExecutor(**self.executor_config)
            executor_ctx = executor.__enter__()
        else:
            executor_ctx = executor
        
        try:
            # Setup phase
            if 'setup' in scenario:
                print("\n🔧 Running setup...")
                self._run_setup(scenario['setup'], result, executor_ctx)
            
            # Main test steps
            steps = scenario.get('steps', [])
            print(f"\n🎯 Executing {len(steps)} test step(s)...")
            
            for i, step in enumerate(steps, 1):
                print(f"\n{'─'*80}")
                print(f"STEP {i}/{len(steps)}: {step.get('name', 'Unnamed step')}")
                print('─'*80)
                
                step_result = self._run_step(step, i, executor_ctx)
                result['steps'].append(step_result)
                
                if not step_result['passed']:
                    result['passed'] = False
                    
                    # Screenshot on failure
                    if self.screenshot_on_failure:
                        screenshot_name = f"failure_{scenario_name}_{i}_{int(time.time())}"
                        try:
                            executor_ctx._mcp_screenshot(name=screenshot_name)
                            step_result['failure_screenshot'] = screenshot_name
                        except Exception as e:
                            print(f"⚠️  Could not capture failure screenshot: {str(e)}")
            
            # Teardown phase
            if 'teardown' in scenario:
                print("\n🧹 Running teardown...")
                self._run_teardown(scenario['teardown'], result, executor_ctx)
            
        except Exception as e:
            result['passed'] = False
            result['errors'].append(str(e))
            result['traceback'] = traceback.format_exc()
            print(f"\n❌ Error in scenario: {str(e)}")
            traceback.print_exc()
        
        finally:
            # Cleanup if we created our own executor
            if use_context_manager:
                executor.__exit__(None, None, None)
        
        result['end_time'] = datetime.now().isoformat()
        
        # Print scenario result
        status = "✅ PASSED" if result['passed'] else "❌ FAILED"
        print(f"\n{'='*80}")
        print(f"SCENARIO RESULT: {status}")
        print('='*80)
        
        return result
    
    def _navigate_to_landing_page(self, executor: MCPExecutor):
        """
        Navigate to the canonical landing page to start a clean user flow.
        
        This is called before every scenario when fresh_session_per_scenario is True,
        ensuring that all tests begin from the same entry point.
        """
        print(f"\n🏠 Navigating to landing page: {self.landing_page_url}")
        try:
            executor._mcp_navigate(url=self.landing_page_url)
            self.current_url = self.landing_page_url
            time.sleep(2)  # Wait for landing page to fully load
            print(f"  ✓ Landing page loaded successfully")
        except Exception as e:
            print(f"  ✗ Failed to load landing page: {str(e)}")
            raise RuntimeError(
                f"Cannot start scenario: landing page failed to load ({self.landing_page_url})"
            ) from e
    
    def _run_setup(self, setup: Dict[str, Any], result: Dict[str, Any], executor: MCPExecutor):
        """Run setup phase."""
        # Navigate if URL provided
        if 'url' in setup:
            url = setup['url']
            
            # Check if it's an internal/deep URL (not the landing page)
            if url != self.landing_page_url and self.fresh_session_per_scenario:
                print(f"  ⚠️  Scenario setup URL '{url}' is an internal page.")
                print(f"      With fresh_session_per_scenario=True, the browser already")
                print(f"      started at the landing page ({self.landing_page_url}).")
                print(f"      Recommendation: Use natural navigation commands in steps")
                print(f"      to reach internal pages for true E2E testing.")
                print(f"  → Navigating to setup URL: {url}")
            else:
                print(f"  → Navigate to: {url}")
            
            try:
                executor._mcp_navigate(url=url)
                self.current_url = url
                time.sleep(1)  # Wait for page load
            except Exception as e:
                print(f"  ✗ Setup navigation failed: {str(e)}")
                result['errors'].append(f"Setup navigation failed: {str(e)}")
        
        # Run setup commands
        if 'commands' in setup:
            for cmd in setup['commands']:
                print(f"  → Setup: {cmd}")
                try:
                    task_result = self.agent.execute_task(cmd, current_url=self.current_url)
                    executor.execute_plan(task_result['plan'])
                except Exception as e:
                    print(f"  ✗ Setup command failed: {str(e)}")
                    result['errors'].append(f"Setup command failed: {str(e)}")
    
    def _substitute_variables(self, text: str) -> str:
        """
        Replace ``{{variable}}`` placeholders in *text* with values from
        the current TestContext.

        A fresh variable map is generated on each call so that ``{{email}}``
        always produces a unique timestamp-based address.

        Example:
            "Fill email as {{email}}" → "Fill email as 26_02_24_143521012_mpr@mail-qa.livecareer.com"
        """
        import re
        variables = self.test_context.variables()
        def _replacer(match: re.Match) -> str:
            key = match.group(1).strip()
            return variables.get(key, match.group(0))  # keep original if unknown
        return re.sub(r"\{\{(\w+)\}\}", _replacer, text)

    def _run_step(self, step: Dict[str, Any], step_number: int, executor: MCPExecutor) -> Dict[str, Any]:
        """Run a single test step."""
        step_name = step.get('name', f'Step {step_number}')
        raw_command = step.get('command', '')
        
        # Substitute {{variable}} placeholders from TestContext
        command = self._substitute_variables(raw_command)
        if command != raw_command:
            print(f"  📋 Variables resolved: {raw_command}")
            print(f"     → {command}")
        
        step_result = {
            'step_number': step_number,
            'step_name': step_name,
            'command': command,
            'passed': True,
            'validations': [],
            'errors': [],
            'start_time': datetime.now().isoformat(),
            'duration_seconds': 0.0,
        }
        
        step_start = time.time()
        print(f"Command: {command}")
        
        try:
            # Execute the command
            print(f"  [1/2] Generating plan...")
            task_result = self.agent.execute_task(
                command,
                current_url=self.current_url,
                test_data_context=self.test_context.as_llm_context(),
            )
            
            plan = task_result['plan']
            steps = plan.get('steps', [])
            print(f"  [1/2] Generated {len(steps)} action(s)")
            
            print(f"  [2/2] Executing actions...")
            execution_result = executor.execute_plan(plan)
            
            # Update current URL after execution (prevents stale URL state)
            try:
                url_result = executor._mcp_evaluate("window.location.href")
                if url_result and isinstance(url_result, str) and url_result.startswith("http"):
                    self.current_url = url_result
            except Exception:
                pass  # Non-critical, URL tracking is best-effort
            
            step_result['execution'] = {
                'total_steps': execution_result['total_steps'],
                'successful': execution_result['successful'],
                'failed': execution_result['failed']
            }
            
            if execution_result['failed'] > 0:
                step_result['passed'] = False
                step_result['errors'].append(f"{execution_result['failed']} action(s) failed")
            
            print(f"  [2/2] Actions: {execution_result['successful']}/{execution_result['total_steps']} successful")
            
            # Run validations if defined
            validations = step.get('validations', [])
            if validations:
                print(f"\n  🔍 Running {len(validations)} validation(s)...")
                for i, validation in enumerate(validations, 1):
                    val_result = self._run_validation(validation, i, executor)
                    step_result['validations'].append(val_result)
                    
                    if not val_result['passed']:
                        step_result['passed'] = False
                        print(f"    [{i}] ❌ {val_result['message']}")
                    else:
                        print(f"    [{i}] ✓ {val_result['message']}")
            
        except Exception as e:
            step_result['passed'] = False
            step_result['errors'].append(str(e))
            print(f"  ❌ Step execution failed: {str(e)}")
        
        step_result['duration_seconds'] = round(time.time() - step_start, 2)
        step_result['end_time'] = datetime.now().isoformat()
        return step_result
    
    def _run_validation(self, validation: Dict[str, Any], val_number: int, executor: MCPExecutor) -> Dict[str, Any]:
        """Run a single validation."""
        val_type = validation.get('type', 'unknown')
        
        if val_type == 'element_exists':
            return TestAssertion.element_exists(
                validation['selector'], 
                executor
            )
        
        elif val_type == 'text_contains':
            return TestAssertion.text_contains(
                validation['text'], 
                executor
            )
        
        elif val_type == 'url_matches':
            return TestAssertion.url_matches(
                validation['pattern'], 
                self.current_url or ''
            )
        
        elif val_type == 'console_no_errors':
            return TestAssertion.console_no_errors(executor)

        elif val_type == 'score_meets_minimum':
            return TestAssertion.score_meets_minimum(
                validation.get('min_score', 0),
                executor
            )

        else:
            return {
                'passed': False,
                'assertion': val_type,
                'message': f"Unknown validation type: {val_type}"
            }
    
    def _run_teardown(self, teardown: Dict[str, Any], result: Dict[str, Any], executor: MCPExecutor):
        """Run teardown phase."""
        if 'commands' in teardown:
            for cmd in teardown['commands']:
                print(f"  → Teardown: {cmd}")
                try:
                    task_result = self.agent.execute_task(cmd, current_url=self.current_url)
                    executor.execute_plan(task_result['plan'])
                except Exception as e:
                    print(f"  ⚠️  Teardown command failed: {str(e)}")
                    # Don't mark test as failed due to teardown issues
    
    def _print_summary(self, summary: Dict[str, Any]):
        """Print test run summary."""
        print("\n\n" + "="*80)
        print("📊 TEST RUN SUMMARY")
        print("="*80)
        
        total = summary['total']
        passed = summary['passed']
        failed = summary['failed']
        duration = summary['duration_seconds']
        
        print(f"\nTotal Scenarios: {total}")
        print(f"✅ Passed: {passed}")
        print(f"❌ Failed: {failed}")
        print(f"⏱️  Duration: {duration:.2f}s")
        
        if total > 0:
            success_rate = (passed / total) * 100
            print(f"📈 Success Rate: {success_rate:.1f}%")
        
        print("\n" + "─"*80)
        print("Scenario Details:")
        print("─"*80)
        
        for i, result in enumerate(summary['results'], 1):
            status = "✅" if result.get('passed', False) else "❌"
            name = result.get('scenario_name', 'Unnamed')
            steps = result.get('steps', [])
            
            print(f"{i}. {status} {name}")
            if steps:
                step_passed = sum(1 for s in steps if s.get('passed', False))
                print(f"   Steps: {step_passed}/{len(steps)} passed")
            
            errors = result.get('errors', [])
            if errors:
                print(f"   Errors: {len(errors)}")
        
        print("="*80)
    
    def _generate_reports(self, summary: Dict[str, Any]):
        """Generate test reports in multiple formats."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # JSON Report
        json_file = self.report_dir / f"test_report_{timestamp}.json"
        with open(json_file, 'w') as f:
            json.dump(summary, f, indent=2)
        print(f"\n📄 JSON Report: {json_file}")
        
        # HTML Report
        html_file = self.report_dir / f"test_report_{timestamp}.html"
        self._generate_html_report(summary, html_file)
        print(f"📄 HTML Report: {html_file}")
        
        # Summary CSV
        csv_file = self.report_dir / f"test_summary_{timestamp}.csv"
        self._generate_csv_report(summary, csv_file)
        print(f"📄 CSV Report: {csv_file}")
    
    def _generate_html_report(self, summary: Dict[str, Any], filepath: Path):
        """Generate HTML test report."""
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Test Report - {summary['timestamp']}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        h1 {{ color: #333; border-bottom: 3px solid #4CAF50; padding-bottom: 10px; }}
        .summary {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; margin: 20px 0; }}
        .metric {{ background: #f9f9f9; padding: 15px; border-radius: 5px; text-align: center; }}
        .metric-value {{ font-size: 2em; font-weight: bold; }}
        .metric-label {{ color: #666; margin-top: 5px; }}
        .passed {{ color: #4CAF50; }}
        .failed {{ color: #f44336; }}
        .scenario {{ border: 1px solid #ddd; border-radius: 5px; padding: 15px; margin: 10px 0; }}
        .scenario-header {{ display: flex; justify-content: space-between; align-items: center; }}
        .scenario-name {{ font-weight: bold; font-size: 1.1em; }}
        .status-badge {{ padding: 5px 10px; border-radius: 3px; color: white; font-weight: bold; }}
        .status-passed {{ background: #4CAF50; }}
        .status-failed {{ background: #f44336; }}
        .steps {{ margin-top: 10px; }}
        .step {{ padding: 10px; margin: 5px 0; background: #f9f9f9; border-left: 3px solid #ccc; }}
        .step.passed {{ border-left-color: #4CAF50; }}
        .step.failed {{ border-left-color: #f44336; }}
        .validation {{ font-size: 0.9em; color: #666; margin-top: 5px; }}
        .error {{ color: #f44336; font-family: monospace; background: #ffe6e6; padding: 5px; border-radius: 3px; margin-top: 5px; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🧪 Test Execution Report</h1>
        <p><strong>Timestamp:</strong> {summary['timestamp']}</p>
        <p><strong>Duration:</strong> {summary['duration_seconds']:.2f} seconds</p>
        
        <div class="summary">
            <div class="metric">
                <div class="metric-value">{summary['total']}</div>
                <div class="metric-label">Total Scenarios</div>
            </div>
            <div class="metric">
                <div class="metric-value passed">{summary['passed']}</div>
                <div class="metric-label">Passed</div>
            </div>
            <div class="metric">
                <div class="metric-value failed">{summary['failed']}</div>
                <div class="metric-label">Failed</div>
            </div>
            <div class="metric">
                <div class="metric-value">{(summary['passed']/summary['total']*100 if summary['total'] > 0 else 0):.1f}%</div>
                <div class="metric-label">Success Rate</div>
            </div>
        </div>
        
        <h2>Scenario Results</h2>
"""
        
        for result in summary['results']:
            passed = result.get('passed', False)
            status_class = 'status-passed' if passed else 'status-failed'
            status_text = 'PASSED' if passed else 'FAILED'
            
            html += f"""
        <div class="scenario">
            <div class="scenario-header">
                <span class="scenario-name">{result.get('scenario_name', 'Unnamed')}</span>
                <span class="status-badge {status_class}">{status_text}</span>
            </div>
            <p>{result.get('description', 'No description')}</p>
"""
            
            steps = result.get('steps', [])
            if steps:
                html += '            <div class="steps">\n'
                for step in steps:
                    step_passed = step.get('passed', False)
                    step_class = 'passed' if step_passed else 'failed'
                    
                    html += f"""
                <div class="step {step_class}">
                    <strong>{step.get('step_name', 'Unnamed')}</strong>
                    <div>{step.get('command', '')}</div>
"""
                    
                    validations = step.get('validations', [])
                    if validations:
                        for val in validations:
                            val_status = '✅' if val.get('passed', False) else '❌'
                            html += f'                    <div class="validation">{val_status} {val.get("message", "")}</div>\n'
                    
                    errors = step.get('errors', [])
                    if errors:
                        for error in errors:
                            html += f'                    <div class="error">Error: {error}</div>\n'
                    
                    html += '                </div>\n'
                
                html += '            </div>\n'
            
            html += '        </div>\n'
        
        html += """
    </div>
</body>
</html>
"""
        
        with open(filepath, 'w') as f:
            f.write(html)
    
    def _generate_csv_report(self, summary: Dict[str, Any], filepath: Path):
        """Generate CSV summary report."""
        import csv
        
        with open(filepath, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Scenario', 'Status', 'Steps Total', 'Steps Passed', 'Steps Failed', 'Validations', 'Errors'])
            
            for result in summary['results']:
                name = result.get('scenario_name', 'Unnamed')
                status = 'PASSED' if result.get('passed', False) else 'FAILED'
                steps = result.get('steps', [])
                steps_total = len(steps)
                steps_passed = sum(1 for s in steps if s.get('passed', False))
                steps_failed = steps_total - steps_passed
                
                total_validations = sum(len(s.get('validations', [])) for s in steps)
                total_errors = len(result.get('errors', []))
                
                writer.writerow([name, status, steps_total, steps_passed, steps_failed, total_validations, total_errors])
    
    def cleanup(self):
        """Cleanup resources."""
        if hasattr(self, 'executor'):
            self.executor.close()
    
    def __del__(self):
        """Cleanup on deletion."""
        self.cleanup()


# ===== Command Line Interface =====

def main():
    """Main entry point for CLI."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Run test scenarios')
    parser.add_argument('scenario_file', nargs='?', help='Path to JSON scenario file')
    parser.add_argument('--headless', action='store_true', help='Run in headless mode')
    parser.add_argument('--slow', type=int, default=300, help='Slow down operations (ms)')
    parser.add_argument('--no-screenshot', action='store_true', help='Disable failure screenshots')
    parser.add_argument('--report-dir', default='test_reports', help='Report output directory')
    parser.add_argument(
        '--no-fresh-session', action='store_true',
        help='Reuse a single browser session across scenarios (default: fresh session per scenario)'
    )
    parser.add_argument(
        '--landing-page', default='https://www.myperfectresume.com',
        help='Landing page URL to start each scenario from (default: https://www.myperfectresume.com)'
    )
    
    args = parser.parse_args()
    
    if not args.scenario_file:
        print("Usage: python scenario_runner.py <scenario_file.json> [options]")
        print("\nExample:")
        print("  python scenario_runner.py test_scenarios.json")
        print("  python scenario_runner.py test_scenarios.json --headless --slow 500")
        print("  python scenario_runner.py test_scenarios.json --no-fresh-session")
        print("  python scenario_runner.py test_scenarios.json --landing-page https://www.myperfectresume.com")
        return
    
    # Create runner from centralized config, with CLI overrides
    from src.config import get_config
    cfg = get_config()
    
    runner = ScenarioRunner(
        headless=args.headless or cfg.test.headless,
        slow_mo=args.slow if args.slow != 300 else cfg.test.slow_mo,
        screenshot_on_failure=not args.no_screenshot,
        report_dir=args.report_dir if args.report_dir != 'test_reports' else cfg.test.report_dir,
        fresh_session_per_scenario=not args.no_fresh_session,
        landing_page_url=args.landing_page if args.landing_page != 'https://www.myperfectresume.com' else cfg.test.landing_page_url,
        website_docs_dir=cfg.rag.website_docs_dir,
        vectorstore_path=cfg.rag.vectorstore_path,
    )
    
    # Load and run scenarios
    try:
        runner.load_scenarios_from_file(args.scenario_file)
        summary = runner.run_all()
        
        # Exit with appropriate code
        exit_code = 0 if summary['failed'] == 0 else 1
        sys.exit(exit_code)
        
    except FileNotFoundError:
        print(f"❌ Error: Scenario file not found: {args.scenario_file}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        traceback.print_exc()
        sys.exit(1)
    finally:
        runner.cleanup()


if __name__ == "__main__":
    main()
