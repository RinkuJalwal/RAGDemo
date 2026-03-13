"""
End-to-End Demo: RAG + Playwright MCP Resume Builder Automation

This script demonstrates the complete workflow:
1. User provides a test scenario in natural language
2. RAG retrieves relevant website documentation/locators
3. LLM generates a Playwright MCP execution plan
4. Playwright MCP tools execute the browser automation

Usage:
    python demo_e2e_automation.py
"""

import sys
import os
import json
from typing import Dict, Any, List, Optional
from datetime import datetime

# Add src to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.website_agent import WebsiteAutomationAgent, print_execution_plan
from src.config import get_config
from mcp_executor import MCPExecutor


class E2EAutomationDemo:
    """
    Complete end-to-end automation demonstration.
    Shows how natural language scenarios become browser actions.
    """
    
    def __init__(self, headless: bool = False, slow_mo: int = 500):
        """
        Initialize the E2E demo.
        
        Args:
            headless: Run browser in headless mode
            slow_mo: Slow down operations (milliseconds) for visibility
        """
        print("="*80)
        print("🚀 End-to-End RAG + Playwright MCP Automation Demo")
        print("="*80)
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Headless Mode: {headless}")
        print(f"Slow Motion: {slow_mo}ms")
        print()
        
        # Initialize the RAG-powered website agent from centralized config
        print("[1/3] Initializing RAG Website Agent...")
        self.agent = WebsiteAutomationAgent.from_config(get_config())
        
        print("[2/3] Initializing MCP Executor Configuration...")
        self.executor_config = {
            'headless': headless,
            'slow_mo': slow_mo,
            'auto_screenshot': True  # Take screenshots automatically
        }
        
        print("[3/3] Configuration Complete")
        print("="*80)
        print()
        
        self.headless = headless
        self.slow_mo = slow_mo
        self.execution_log = []
    
    def run_scenario(self, scenario: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a complete test scenario.
        
        Args:
            scenario: Dictionary containing:
                - name: Scenario name
                - description: What we're testing
                - url: Starting URL
                - commands: List of natural language commands
                - expected_pages: List of pages we should visit
        
        Returns:
            Execution results with success/failure details
        """
        print("\n" + "="*80)
        print(f"📋 SCENARIO: {scenario['name']}")
        print("="*80)
        print(f"Description: {scenario['description']}")
        print(f"Starting URL: {scenario.get('url', 'N/A')}")
        print(f"Commands: {len(scenario['commands'])}")
        print()
        
        results = {
            'scenario_name': scenario['name'],
            'start_time': datetime.now().isoformat(),
            'commands_executed': [],
            'success': True,
            'errors': []
        }
        
        # Use context manager to ensure browser cleanup
        with MCPExecutor(**self.executor_config) as executor:
            # Process each command in the scenario
            for i, command in enumerate(scenario['commands'], 1):
            print(f"\n{'─'*80}")
            print(f"COMMAND {i}/{len(scenario['commands'])}: {command}")
            print('─'*80)
            
            try:
                # Step 1: Use RAG to retrieve relevant documentation
                print(f"\n[Step 1/{3}] Retrieving relevant documentation...")
                result = self.agent.execute_task(
                    user_intent=command,
                    top_k=3
                )
                
                # Step 2: Show the generated plan
                print(f"\n[Step 2/{3}] Generated execution plan:")
                plan = result['plan']
                strategy = plan.get('strategy', 'unknown')
                steps = plan.get('steps', [])
                
                print(f"  • Strategy: {strategy}")
                print(f"  • Steps: {len(steps)}")
                
                if steps:
                    for j, step in enumerate(steps, 1):
                        action = step.get('action', 'unknown')
                        desc = step.get('description', 'N/A')
                        print(f"  • Step {j}: {action} - {desc}")
                
                # Step 3: Execute with Playwright MCP (demonstration mode)
                print(f"\n[Step 3/{3}] Executing with Playwright MCP...")
                execution_result = self.executor.execute_plan(plan)
                
                # Record results
                results['commands_executed'].append({
                    'command': command,
                    'plan': plan,
                    'execution': execution_result,
                    'success': execution_result.get('successful', 0) > 0
                })
                
                if execution_result.get('failed', 0) > 0:
                    results['success'] = False
                    results['errors'].append(f"Command {i} had failures: {command}")
                
                print(f"\n✅ Command {i} completed")
                
            except Exception as e:
                print(f"\n❌ Error executing command {i}: {str(e)}")
                results['success'] = False
                results['errors'].append(f"Command {i} exception: {str(e)}")
                results['commands_executed'].append({
                    'command': command,
                    'error': str(e),
                    'success': False
                })
        
        results['end_time'] = datetime.now().isoformat()
        
        # Print summary
        self._print_scenario_summary(results)
        
        return results
    
    def _print_scenario_summary(self, results: Dict[str, Any]):
        """Print a summary of scenario execution."""
        print("\n" + "="*80)
        print("📊 SCENARIO EXECUTION SUMMARY")
        print("="*80)
        print(f"Scenario: {results['scenario_name']}")
        print(f"Status: {'✅ SUCCESS' if results['success'] else '❌ FAILED'}")
        print(f"Commands Executed: {len(results['commands_executed'])}")
        
        successful = sum(1 for cmd in results['commands_executed'] if cmd.get('success', False))
        print(f"Successful: {successful}/{len(results['commands_executed'])}")
        
        if results['errors']:
            print(f"\n❌ Errors ({len(results['errors'])}):")
            for error in results['errors']:
                print(f"  • {error}")
        
        print("="*80)
    
    def run_demo_scenarios(self):
        """Run a set of predefined demo scenarios."""
        
        scenarios = [
            {
                "name": "Contact Information Entry",
                "description": "Fill out the contact information page with user details",
                "url": "https://resume-builder.com/build-resume/section/cntc",
                "commands": [
                    "Fill in first name as John and last name as Doe",
                    "Enter email address john.doe@example.com",
                    "Add phone number 555-123-4567",
                    "Enter city as San Francisco"
                ],
                "expected_pages": ["contact_info"]
            },
            {
                "name": "Work Experience Addition",
                "description": "Add work history to the resume",
                "url": "https://resume-builder.com/build-resume/section/work",
                "commands": [
                    "Add job title as Senior Software Engineer",
                    "Enter company name as Google",
                    "Set employment dates from January 2020 to Present",
                    "Add key achievements and responsibilities"
                ],
                "expected_pages": ["work_history"]
            },
            {
                "name": "Education Entry",
                "description": "Add educational background",
                "url": "https://resume-builder.com/build-resume/section/education",
                "commands": [
                    "Enter school name as Stanford University",
                    "Select degree type as Bachelor's",
                    "Set field of study as Computer Science",
                    "Add graduation year as 2019"
                ],
                "expected_pages": ["education"]
            },
            {
                "name": "Skills Addition",
                "description": "Add technical and soft skills",
                "url": "https://resume-builder.com/build-resume/section/skills",
                "commands": [
                    "Add skill Python with expert level",
                    "Add skill JavaScript",
                    "Add skill Cloud Computing"
                ],
                "expected_pages": ["skills"]
            }
        ]
        
        print("\n" + "🎬 "*20)
        print("RUNNING DEMO SCENARIOS")
        print("🎬 "*20 + "\n")
        
        all_results = []
        
        for i, scenario in enumerate(scenarios, 1):
            print(f"\n{'🎯 '*30}")
            print(f"DEMO {i}/{len(scenarios)}")
            print(f"{'🎯 '*30}")
            
            result = self.run_scenario(scenario)
            all_results.append(result)
            
            # Pause between scenarios
            if i < len(scenarios):
                print("\n" + "⏸️ "*20)
                input("Press Enter to continue to next scenario...")
        
        # Final summary
        self._print_final_summary(all_results)
        
        return all_results
    
    def _print_final_summary(self, all_results: List[Dict[str, Any]]):
        """Print final summary of all scenarios."""
        print("\n\n" + "="*80)
        print("🏆 FINAL SUMMARY - ALL SCENARIOS")
        print("="*80)
        
        total_scenarios = len(all_results)
        successful_scenarios = sum(1 for r in all_results if r['success'])
        
        print(f"Total Scenarios: {total_scenarios}")
        print(f"Successful: {successful_scenarios}")
        print(f"Failed: {total_scenarios - successful_scenarios}")
        print(f"Success Rate: {(successful_scenarios/total_scenarios)*100:.1f}%")
        
        print("\n📋 Scenario Details:")
        for i, result in enumerate(all_results, 1):
            status = "✅" if result['success'] else "❌"
            commands = len(result['commands_executed'])
            print(f"  {i}. {status} {result['scenario_name']} ({commands} commands)")
        
        print("="*80)


def main():
    """Main entry point."""
    print("\n")
    print("╔" + "═"*78 + "╗")
    print("║" + " "*78 + "║")
    print("║" + " RAG + Playwright MCP: End-to-End Resume Builder Automation ".center(78) + "║")
    print("║" + " "*78 + "║")
    print("╚" + "═"*78 + "╝")
    print("\n")
    
    # Check if running in demo mode or custom mode
    if len(sys.argv) > 1 and sys.argv[1] == "custom":
        print("🔧 Custom Scenario Mode")
        print("Enter your test scenario (or 'demo' for predefined scenarios):\n")
        
        # Custom scenario input
        demo = E2EAutomationDemo(headless=False, slow_mo=500)
        
        scenario_name = input("Scenario Name: ")
        description = input("Description: ")
        url = input("Starting URL (or press Enter to skip): ")
        
        print("\nEnter commands (one per line, empty line to finish):")
        commands = []
        while True:
            cmd = input(f"  Command {len(commands)+1}: ")
            if not cmd:
                break
            commands.append(cmd)
        
        custom_scenario = {
            "name": scenario_name,
            "description": description,
            "url": url if url else "N/A",
            "commands": commands
        }
        
        demo.run_scenario(custom_scenario)
        
    else:
        print("🎬 Demo Mode - Running Predefined Scenarios\n")
        print("This will demonstrate:")
        print("  1. Natural language command → RAG retrieval")
        print("  2. LLM generates Playwright MCP plan")
        print("  3. Plan ready for execution")
        print("\nNote: This is a DEMONSTRATION. Actual browser automation requires")
        print("      Playwright MCP to be connected and available.\n")
        
        input("Press Enter to start demo...")
        
        # Run demo scenarios
        demo = E2EAutomationDemo(headless=False, slow_mo=500)
        demo.run_demo_scenarios()
    
    print("\n✨ Demo complete!\n")


if __name__ == "__main__":
    main()
