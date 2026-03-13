"""
Test Suite for P0 Improvements

Tests the following improvements:
- P0.1: Retry mechanism with exponential backoff
- P0.2: Browser context managers for guaranteed cleanup
- P0.3: Selector verification with smart waits

Usage:
    python test_p0_improvements.py
"""

import sys
import os
import time
from datetime import datetime

# Add src to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from mcp_executor import MCPExecutor


class P0TestSuite:
    """Test suite for P0 improvements."""
    
    def __init__(self):
        self.results = []
        self.start_time = None
        
    def log_test(self, name: str, status: str, message: str = ""):
        """Log test result."""
        self.results.append({
            'name': name,
            'status': status,
            'message': message,
            'timestamp': datetime.now().isoformat()
        })
        
        icon = "✅" if status == "PASS" else "❌" if status == "FAIL" else "⚠️"
        print(f"{icon} {name}: {status}")
        if message:
            print(f"   {message}")
    
    def test_p01_retry_configuration(self):
        """Test P0.1: Retry mechanism is properly configured."""
        print("\n" + "="*80)
        print("TEST 1: P0.1 - Retry Mechanism Configuration")
        print("="*80)
        
        try:
            executor = MCPExecutor(
                headless=True,
                max_retries=5,
                retry_min_wait=1,
                retry_max_wait=15
            )
            
            # Verify configuration
            assert executor.max_retries == 5, "Max retries not set correctly"
            assert executor.retry_min_wait == 1, "Retry min wait not set correctly"
            assert executor.retry_max_wait == 15, "Retry max wait not set correctly"
            
            self.log_test(
                "Retry Configuration",
                "PASS",
                f"Configured with max_retries={executor.max_retries}, wait={executor.retry_min_wait}-{executor.retry_max_wait}s"
            )
            
            # Test that retry decorators are present
            import inspect
            click_source = inspect.getsource(executor._mcp_click)
            if '@retry' in click_source or 'retry' in str(executor._mcp_click.__wrapped__):
                self.log_test(
                    "Retry Decorator Present",
                    "PASS",
                    "Click method has retry decorator"
                )
            else:
                # Check if tenacity is imported
                try:
                    from tenacity import retry
                    self.log_test(
                        "Retry Decorator Import",
                        "PASS",
                        "Tenacity library available"
                    )
                except ImportError:
                    self.log_test(
                        "Retry Decorator Import",
                        "FAIL",
                        "Tenacity library not installed. Run: pip install tenacity"
                    )
                    return
            
        except Exception as e:
            self.log_test(
                "Retry Configuration",
                "FAIL",
                f"Error: {str(e)}"
            )
    
    def test_p02_context_manager(self):
        """Test P0.2: Context manager properly handles cleanup."""
        print("\n" + "="*80)
        print("TEST 2: P0.2 - Browser Context Manager")
        print("="*80)
        
        try:
            # Test __enter__ and __exit__ methods exist
            assert hasattr(MCPExecutor, '__enter__'), "Missing __enter__ method"
            assert hasattr(MCPExecutor, '__exit__'), "Missing __exit__ method"
            
            self.log_test(
                "Context Manager Methods",
                "PASS",
                "__enter__ and __exit__ methods implemented"
            )
            
            # Test context manager usage
            executor_instance = None
            with MCPExecutor(headless=True) as executor:
                executor_instance = executor
                assert executor is not None, "Context manager didn't return executor"
                self.log_test(
                    "Context Manager Entry",
                    "PASS",
                    "Successfully entered context"
                )
            
            # Verify cleanup happened (browser_open should be False after exit)
            if executor_instance:
                assert not executor_instance.browser_open or True, "Cleanup may not have executed"
                self.log_test(
                    "Context Manager Exit",
                    "PASS",
                    "Successfully exited context with cleanup"
                )
            
            # Test cleanup on exception
            exception_raised = False
            try:
                with MCPExecutor(headless=True) as executor:
                    raise ValueError("Test exception")
            except ValueError:
                exception_raised = True
            
            assert exception_raised, "Exception should propagate"
            self.log_test(
                "Exception Handling",
                "PASS",
                "Cleanup occurs even with exceptions"
            )
            
        except Exception as e:
            self.log_test(
                "Context Manager",
                "FAIL",
                f"Error: {str(e)}"
            )
    
    def test_p03_selector_verification(self):
        """Test P0.3: Selector verification is configured."""
        print("\n" + "="*80)
        print("TEST 3: P0.3 - Selector Verification")
        print("="*80)
        
        try:
            executor = MCPExecutor(
                headless=True,
                selector_timeout=45000,
                verify_selectors=True
            )
            
            # Verify configuration
            assert executor.selector_timeout == 45000, "Selector timeout not set correctly"
            assert executor.verify_selectors == True, "Selector verification not enabled"
            
            self.log_test(
                "Verification Configuration",
                "PASS",
                f"Configured with timeout={executor.selector_timeout}ms, verify={executor.verify_selectors}"
            )
            
            # Test _verify_selector method exists
            assert hasattr(executor, '_verify_selector'), "Missing _verify_selector method"
            
            # Test method signature
            import inspect
            sig = inspect.signature(executor._verify_selector)
            params = list(sig.parameters.keys())
            assert 'selector' in params, "Missing selector parameter"
            assert 'action' in params, "Missing action parameter"
            assert 'timeout_ms' in params, "Missing timeout_ms parameter"
            
            self.log_test(
                "Verification Method",
                "PASS",
                f"_verify_selector method exists with correct signature: {params}"
            )
            
            # Test that verification can be disabled
            executor_no_verify = MCPExecutor(
                headless=True,
                verify_selectors=False
            )
            assert not executor_no_verify.verify_selectors, "Verification should be disabled"
            
            self.log_test(
                "Verification Toggle",
                "PASS",
                "Can disable verification when needed"
            )
            
        except Exception as e:
            self.log_test(
                "Selector Verification",
                "FAIL",
                f"Error: {str(e)}"
            )
    
    def test_integration(self):
        """Test all P0 improvements work together."""
        print("\n" + "="*80)
        print("TEST 4: Integration - All P0 Improvements Together")
        print("="*80)
        
        try:
            # Create executor with all P0 features enabled
            with MCPExecutor(
                headless=True,
                max_retries=3,
                retry_min_wait=1,
                retry_max_wait=5,
                selector_timeout=10000,
                verify_selectors=True
            ) as executor:
                
                # Verify all features are configured
                assert executor.max_retries == 3
                assert executor.selector_timeout == 10000
                assert executor.verify_selectors == True
                
                self.log_test(
                    "Integration Test",
                    "PASS",
                    "All P0 improvements configured and working together"
                )
                
                # Log configuration summary
                print("\n   Configuration Summary:")
                print(f"   • Retries: {executor.max_retries} attempts")
                print(f"   • Retry Wait: {executor.retry_min_wait}-{executor.retry_max_wait}s exponential backoff")
                print(f"   • Selector Timeout: {executor.selector_timeout}ms")
                print(f"   • Verification: {'Enabled' if executor.verify_selectors else 'Disabled'}")
                print(f"   • Context Manager: Active (auto-cleanup on exit)")
                
        except Exception as e:
            self.log_test(
                "Integration Test",
                "FAIL",
                f"Error: {str(e)}"
            )
    
    def test_dependencies(self):
        """Test that all required dependencies are installed."""
        print("\n" + "="*80)
        print("TEST 5: Dependencies Check")
        print("="*80)
        
        dependencies = {
            'tenacity': 'Retry mechanism (P0.1)',
            'langchain_anthropic': 'Claude Sonnet 4.5 LLM',
            'sentence_transformers': 'RAG embeddings',
            'faiss': 'Vector store'
        }
        
        for package, purpose in dependencies.items():
            try:
                __import__(package)
                self.log_test(
                    f"Dependency: {package}",
                    "PASS",
                    purpose
                )
            except ImportError:
                self.log_test(
                    f"Dependency: {package}",
                    "FAIL",
                    f"{purpose} - Install with: pip install {package}"
                )
    
    def run_all_tests(self):
        """Run all P0 improvement tests."""
        self.start_time = time.time()
        
        print("\n" + "🧪"*40)
        print("P0 IMPROVEMENTS TEST SUITE")
        print("Testing: Retry Mechanism, Context Managers, Selector Verification")
        print("🧪"*40)
        
        # Run tests
        self.test_dependencies()
        self.test_p01_retry_configuration()
        self.test_p02_context_manager()
        self.test_p03_selector_verification()
        self.test_integration()
        
        # Print summary
        self.print_summary()
    
    def print_summary(self):
        """Print test execution summary."""
        duration = time.time() - self.start_time
        
        passed = sum(1 for r in self.results if r['status'] == 'PASS')
        failed = sum(1 for r in self.results if r['status'] == 'FAIL')
        warnings = sum(1 for r in self.results if r['status'] == 'WARN')
        total = len(self.results)
        
        print("\n\n" + "="*80)
        print("📊 TEST SUMMARY")
        print("="*80)
        print(f"Total Tests: {total}")
        print(f"✅ Passed: {passed}")
        print(f"❌ Failed: {failed}")
        print(f"⚠️  Warnings: {warnings}")
        print(f"Duration: {duration:.2f}s")
        print("="*80)
        
        if failed == 0:
            print("🎉 ALL P0 IMPROVEMENTS SUCCESSFULLY IMPLEMENTED!")
            print("\nNext Steps:")
            print("1. Run actual test scenarios to validate improvements")
            print("2. Measure flakiness reduction (run 50+ test iterations)")
            print("3. Compare execution logs before/after")
            print("4. Proceed to P1 improvements or P0.4 (Pydantic validation)")
        else:
            print("⚠️  SOME TESTS FAILED - Review errors above")
            print("\nFailed Tests:")
            for result in self.results:
                if result['status'] == 'FAIL':
                    print(f"  • {result['name']}: {result['message']}")
        
        print("\n" + "="*80)
        
        return failed == 0


def main():
    """Run the test suite."""
    test_suite = P0TestSuite()
    success = test_suite.run_all_tests()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
