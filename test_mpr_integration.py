"""
Test script to verify MPR locators integration with RAG system
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.website_agent import WebsiteAutomationAgent, print_execution_plan

def test_mpr_locators():
    """Test the MPR locators with RAG system."""
    print("=" * 80)
    print("Testing MPR Locators Integration with RAG System")
    print("=" * 80)
    
    # Initialize agent with MPR locators directory
    print("\n[STEP 1] Initializing Website Automation Agent...")
    agent = WebsiteAutomationAgent(
        website_docs_dir="data/website_docs/mpr_locators",
        vectorstore_path="website_vectorstore"
    )
    
    # Test commands for different pages
    test_scenarios = [
        {
            "name": "Personal Information Page",
            "commands": [
                "Fill in first name and last name",
                "Enter email address",
                "Add phone number"
            ]
        },
        {
            "name": "Work Experience Page",
            "commands": [
                "Add my job title as Software Engineer",
                "Enter company name",
                "Add job responsibilities"
            ]
        },
        {
            "name": "Education Page",
            "commands": [
                "Enter my school name",
                "Select degree type",
                "Add graduation date"
            ]
        },
        {
            "name": "Skills Page",
            "commands": [
                "Add technical skills",
                "Select skill from dropdown"
            ]
        },
        {
            "name": "Template Selection",
            "commands": [
                "Choose a professional template",
                "Preview the template"
            ]
        }
    ]
    
    # Run tests
    for scenario in test_scenarios:
        print(f"\n{'='*80}")
        print(f"SCENARIO: {scenario['name']}")
        print('='*80)
        
        for cmd in scenario['commands']:
            print(f"\n[COMMAND] {cmd}")
            print('-'*80)
            
            result = agent.execute_task(cmd)
            
            # Print summary
            plan = result.get('plan', {})
            steps = plan.get('steps', [])
            strategy = plan.get('strategy', 'unknown')
            
            print(f"Strategy: {strategy}")
            print(f"Steps generated: {len(steps)}")
            
            if steps:
                print(f"First step: {steps[0].get('action', 'N/A')}")
            else:
                print("⚠️  No steps generated")
            
            print()

def test_specific_locators():
    """Test retrieval of specific locator types."""
    print("\n" + "=" * 80)
    print("Testing Specific Locator Retrieval")
    print("=" * 80)
    
    agent = WebsiteAutomationAgent(
        website_docs_dir="data/website_docs/mpr_locators",
        vectorstore_path="website_vectorstore"
    )
    
    queries = [
        "next button",
        "email input field",
        "job title textbox",
        "professional template",
        "save and continue button",
        "work experience section"
    ]
    
    for query in queries:
        print(f"\n[QUERY] {query}")
        print('-'*80)
        context = agent.retrieve_context(query, top_k=2)
        
        if context:
            # Show snippet of retrieved context
            snippet = context[:300] + "..." if len(context) > 300 else context
            print(f"✓ Retrieved context: {len(context)} characters")
            print(f"Snippet: {snippet}")
        else:
            print("⚠️  No context retrieved")

if __name__ == "__main__":
    print("\nMPR Locators - RAG Integration Test")
    print("=" * 80)
    print("This script tests if the MPR locators can be used with the RAG system")
    print("=" * 80)
    
    try:
        # Test basic integration
        test_mpr_locators()
        
        # Test specific locator retrieval
        test_specific_locators()
        
        print("\n" + "=" * 80)
        print("✓ Test completed successfully!")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
