#!/usr/bin/env python
"""Quick test script to verify Langfuse integration."""

import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


def test_langfuse_import():
    """Test if Langfuse package is installed."""
    print("Testing Langfuse package import...")
    try:
        from langfuse import Langfuse
        print("✓ Langfuse package imported successfully")
        return True
    except ImportError as e:
        print(f"✗ Failed to import Langfuse: {e}")
        print("  Run: pip install langfuse==5.1.0")
        return False


def test_tracing_module():
    """Test if tracing module works."""
    print("\nTesting tracing module...")
    try:
        from evaluation.langfuse_setup.tracing import (
            tracing_enabled,
            build_langgraph_callback_handler,
            build_workflow_trace,
        )
        print("✓ Tracing module imported successfully")
        return True
    except ImportError as e:
        print(f"✗ Failed to import tracing module: {e}")
        return False


def test_environment_config():
    """Test if environment variables are configured."""
    print("\nChecking environment configuration...")
    
    tracing = os.getenv("TRACING_ENABLED", "false").lower()
    public_key = os.getenv("LANGFUSE_PUBLIC_KEY", "")
    secret_key = os.getenv("LANGFUSE_SECRET_KEY", "")
    host = os.getenv("LANGFUSE_HOST", "")
    
    print(f"  TRACING_ENABLED: {tracing}")
    print(f"  LANGFUSE_PUBLIC_KEY: {'[SET]' if public_key else '[NOT SET]'}")
    print(f"  LANGFUSE_SECRET_KEY: {'[SET]' if secret_key else '[NOT SET]'}")
    print(f"  LANGFUSE_HOST: {host or '[NOT SET]'}")
    
    if tracing in ("true", "1", "yes", "on"):
        print("✓ Tracing is ENABLED")
        if not public_key or not secret_key:
            print("⚠ Warning: Tracing enabled but API keys not set")
            print("  Set LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY in .env")
            return False
        if not host:
            print("⚠ Warning: LANGFUSE_HOST not set, will use default")
        print("✓ Environment configuration looks good")
        return True
    else:
        print("ℹ Tracing is DISABLED")
        print("  Set TRACING_ENABLED=true in .env to enable")
        return True


def test_tracing_functionality():
    """Test if tracing can be initialized."""
    print("\nTesting tracing functionality...")
    
    from evaluation.langfuse_setup.tracing import tracing_enabled
    
    if not tracing_enabled():
        print("ℹ Tracing is disabled, skipping functionality test")
        return True
    
    try:
        from evaluation.langfuse_setup.tracing import create_langfuse_client
        
        client = create_langfuse_client()
        if client is None:
            print("✗ Failed to create Langfuse client (returned None)")
            return False
        
        print("✓ Langfuse client created successfully")
        
        # Try to send a test trace
        print("  Sending test trace...")
        from evaluation.langfuse_setup.tracing import send_trace
        
        test_data = {
            "test": "This is a test trace",
            "status": "success"
        }
        
        send_trace(test_data, name="test-trace")
        print("✓ Test trace sent successfully")
        return True
        
    except RuntimeError as e:
        print(f"✗ Tracing functionality test failed: {e}")
        return False
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        return False


def test_callback_handler():
    """Test if callback handler can be created."""
    print("\nTesting LangGraph callback handler...")
    
    try:
        from evaluation.langfuse_setup.tracing import build_langgraph_callback_handler
        
        callback = build_langgraph_callback_handler(
            role="sales",
            case_id="test-001",
            group="test",
            user_id="test-user",
            conversation_id="test-conv",
            provider="groq"
        )
        
        from evaluation.langfuse_setup.tracing import tracing_enabled
        
        if tracing_enabled():
            if callback is None:
                print("✗ Callback handler is None (should be created when tracing enabled)")
                return False
            print(f"✓ Callback handler created: {type(callback).__name__}")
        else:
            if callback is not None:
                print("✗ Callback handler should be None when tracing disabled")
                return False
            print("✓ Callback handler correctly returns None (tracing disabled)")
        
        return True
        
    except Exception as e:
        print(f"✗ Failed to create callback handler: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("  Langfuse Integration Test Suite")
    print("=" * 60)
    print()
    
    # Load environment variables
    from dotenv import load_dotenv
    env_path = project_root / ".env"
    if env_path.exists():
        load_dotenv(env_path)
        print(f"Loaded environment from: {env_path}")
    else:
        print(f"⚠ Warning: .env file not found at {env_path}")
    
    print()
    
    results = []
    
    # Run tests
    results.append(("Package Import", test_langfuse_import()))
    results.append(("Tracing Module", test_tracing_module()))
    results.append(("Environment Config", test_environment_config()))
    results.append(("Tracing Functionality", test_tracing_functionality()))
    results.append(("Callback Handler", test_callback_handler()))
    
    # Summary
    print()
    print("=" * 60)
    print("  Test Summary")
    print("=" * 60)
    print()
    
    for test_name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  {status}: {test_name}")
    
    print()
    
    total = len(results)
    passed = sum(1 for _, p in results if p)
    
    print(f"Results: {passed}/{total} tests passed")
    print()
    
    if passed == total:
        print("✓ All tests passed! Langfuse integration is ready.")
        print()
        print("Next steps:")
        print("  1. Start Langfuse (if using self-hosted):")
        print("     docker compose -f docker-compose.langfuse.yml up -d")
        print("  2. Run a test question:")
        print('     python -m app.cli "test question"')
        print("  3. View traces at your Langfuse host")
        return 0
    else:
        print("⚠ Some tests failed. Please review the output above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
