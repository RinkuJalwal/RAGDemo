"""
Example: Using ScenarioRunner Programmatically

This script shows how to create and run test scenarios using Python code
instead of JSON files. Useful for dynamic test generation or integration
with existing test frameworks.
"""

from scenario_runner import ScenarioRunner


def example_basic_usage():
    """Basic usage: Create runner, add scenarios, run."""
    print("="*80)
    print("Example 1: Basic Usage")
    print("="*80)
    
    # Create runner
    runner = ScenarioRunner(
        headless=False,
        slow_mo=500,
        screenshot_on_failure=True
    )
    
    # Define a scenario
    scenario = {
        "name": "Contact Information Test",
        "description": "Test filling out contact information",
        "setup": {
            "url": "https://www.myperfectresume.com/build-resume/section/cntc"
        },
        "steps": [
            {
                "name": "Enter Name",
                "command": "Fill in first name as Bob and last name as Williams",
                "validations": [
                    {
                        "type": "element_exists",
                        "selector": "input#textFNAM"
                    }
                ]
            },
            {
                "name": "Enter Email",
                "command": "Enter email address bob.williams@example.com",
                "validations": [
                    {
                        "type": "console_no_errors"
                    }
                ]
            }
        ]
    }
    
    # Add and run scenario
    runner.add_scenario(scenario)
    results = runner.run_all()
    
    # Check results
    print(f"\n✅ Test {'PASSED' if results['passed'] == results['total'] else 'FAILED'}")
    
    runner.cleanup()


def example_data_driven():
    """Data-driven testing: Generate scenarios from test data."""
    print("\n" + "="*80)
    print("Example 2: Data-Driven Testing")
    print("="*80)
    
    # Test data
    test_users = [
        {"first_name": "Alice", "last_name": "Anderson", "email": "alice@test.com"},
        {"first_name": "Bob", "last_name": "Brown", "email": "bob@test.com"},
        {"first_name": "Carol", "last_name": "Chen", "email": "carol@test.com"}
    ]
    
    runner = ScenarioRunner(headless=False, slow_mo=300)
    
    # Generate scenarios from data
    for i, user in enumerate(test_users, 1):
        scenario = {
            "name": f"User Registration Test #{i}",
            "description": f"Test registration for {user['first_name']} {user['last_name']}",
            "setup": {
                "url": "https://www.myperfectresume.com/build-resume/section/cntc"
            },
            "steps": [
                {
                    "name": "Fill User Information",
                    "command": f"Fill in first name as {user['first_name']}, last name as {user['last_name']}, and email as {user['email']}",
                    "validations": [
                        {
                            "type": "console_no_errors"
                        }
                    ]
                }
            ]
        }
        runner.add_scenario(scenario)
    
    # Run all scenarios
    results = runner.run_all()
    
    print(f"\n✅ Tested {len(test_users)} users")
    print(f"✅ Pass rate: {(results['passed']/results['total']*100):.1f}%")
    
    runner.cleanup()


def example_custom_validations():
    """Example with multiple validation types."""
    print("\n" + "="*80)
    print("Example 3: Custom Validations")
    print("="*80)
    
    runner = ScenarioRunner(headless=False, slow_mo=400)
    
    scenario = {
        "name": "Work Experience with Validations",
        "description": "Test work experience entry with comprehensive validations",
        "setup": {
            "url": "https://www.myperfectresume.com/build-resume/section/work"
        },
        "steps": [
            {
                "name": "Add Job Position",
                "command": "Add job title as Data Scientist at Amazon from March 2021 to Present",
                "validations": [
                    {
                        "type": "url_matches",
                        "pattern": "work"
                    },
                    {
                        "type": "text_contains",
                        "text": "Data Scientist"
                    },
                    {
                        "type": "console_no_errors"
                    }
                ]
            }
        ]
    }
    
    runner.add_scenario(scenario)
    results = runner.run_all()
    
    # Show validation details
    for result in results['results']:
        for step in result.get('steps', []):
            validations = step.get('validations', [])
            print(f"\n{step['step_name']}:")
            for val in validations:
                status = "✅" if val['passed'] else "❌"
                print(f"  {status} {val['message']}")
    
    runner.cleanup()


def example_with_teardown():
    """Example with setup and teardown."""
    print("\n" + "="*80)
    print("Example 4: Setup and Teardown")
    print("="*80)
    
    runner = ScenarioRunner(headless=False, slow_mo=500)
    
    scenario = {
        "name": "Complete Form Flow",
        "description": "Full flow with setup and teardown",
        "setup": {
            "url": "https://www.myperfectresume.com/build-resume/section/cntc",
            "commands": [
                "Wait for page to fully load"
            ]
        },
        "steps": [
            {
                "name": "Fill Contact Form",
                "command": "Fill in first name as Test, last name as User, and email as test@example.com",
                "validations": [
                    {
                        "type": "element_exists",
                        "selector": "input"
                    }
                ]
            },
            {
                "name": "Proceed to Next Section",
                "command": "Click the next button to proceed",
                "validations": [
                    {
                        "type": "console_no_errors"
                    }
                ]
            }
        ],
        "teardown": {
            "commands": [
                "Close any open modals or dialogs"
            ]
        }
    }
    
    runner.add_scenario(scenario)
    results = runner.run_all()
    
    runner.cleanup()


def example_from_json_file():
    """Example: Load scenarios from JSON file."""
    print("\n" + "="*80)
    print("Example 5: Load from JSON File")
    print("="*80)
    
    runner = ScenarioRunner(headless=False, slow_mo=400)
    
    try:
        # Load scenarios from file
        runner.load_scenarios_from_file("test_scenarios_simple.json")
        
        # Run all loaded scenarios
        results = runner.run_all()
        
        print(f"\n📊 Results: {results['passed']}/{results['total']} passed")
        
    except FileNotFoundError:
        print("⚠️  test_scenarios_simple.json not found. Create it first!")
    finally:
        runner.cleanup()


def example_integration_test():
    """Example: Full integration test across multiple pages."""
    print("\n" + "="*80)
    print("Example 6: Multi-Page Integration Test")
    print("="*80)
    
    runner = ScenarioRunner(
        headless=False,
        slow_mo=500,
        screenshot_on_failure=True,
        report_dir="integration_test_reports"
    )
    
    scenario = {
        "name": "Multi-Page Resume Creation",
        "description": "Test resume creation across multiple pages",
        "setup": {
            "url": "https://www.myperfectresume.com/build-resume"
        },
        "steps": [
            {
                "name": "Page 1: Contact Info",
                "command": "Fill contact information with name John Smith, email john@example.com, phone 555-1234",
                "validations": [
                    {
                        "type": "text_contains",
                        "text": "contact"
                    }
                ]
            },
            {
                "name": "Navigate to Work Experience",
                "command": "Click next to go to work experience section",
                "validations": [
                    {
                        "type": "url_matches",
                        "pattern": "work"
                    }
                ]
            },
            {
                "name": "Page 2: Work Experience",
                "command": "Add job title as Software Engineer at Tech Corp",
                "validations": [
                    {
                        "type": "text_contains",
                        "text": "work"
                    }
                ]
            },
            {
                "name": "Navigate to Education",
                "command": "Click next to go to education section",
                "validations": [
                    {
                        "type": "url_matches",
                        "pattern": "education"
                    }
                ]
            },
            {
                "name": "Page 3: Education",
                "command": "Enter school name as State University with Bachelor's degree",
                "validations": [
                    {
                        "type": "console_no_errors"
                    }
                ]
            }
        ]
    }
    
    runner.add_scenario(scenario)
    results = runner.run_all()
    
    print(f"\n📁 Reports saved to: {runner.report_dir.absolute()}")
    
    runner.cleanup()


if __name__ == "__main__":
    # Uncomment the examples you want to run
    
    example_basic_usage()
    
    # example_data_driven()
    
    # example_custom_validations()
    
    # example_with_teardown()
    
    # example_from_json_file()
    
    # example_integration_test()
    
    print("\n" + "="*80)
    print("✨ Examples Complete!")
    print("="*80)
