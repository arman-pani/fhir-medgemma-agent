"""
Test script for MedGemma with Hugging Face Inference API.
Tests the integration with google/medgemma-1.5-4b-it model.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.mcp_client import fetch_patient_context
from backend.medgemma_client import MedGemmaClient


def test_medgemma_integration(patient_id: str):
    """Test MedGemma summary generation."""
    print(f"\n{'='*60}")
    print(f"Testing MedGemma Integration for: {patient_id}")
    print(f"{'='*60}\n")
    
    try:
        # Step 1: Fetch patient context
        print("Step 1: Fetching patient context via MCP...")
        context = fetch_patient_context(patient_id)
        print(f"✓ Patient context fetched")
        print(f"  - Conditions: {len(context.chronic_conditions)}")
        print(f"  - Medications: {len(context.medications)}")
        print(f"  - Allergies: {len(context.allergies)}")
        
        # Step 2: Initialize MedGemma client
        print("\nStep 2: Initializing MedGemma client...")
        client = MedGemmaClient()
        print(f"✓ MedGemma client initialized")
        
        # Step 3: Generate summary
        print("\nStep 3: Generating clinical summary...")
        summary = client.generate_summary(context)
        
        print(f"\n{'='*60}")
        print("Generated Summary:")
        print(f"{'='*60}\n")
        print(summary)
        print(f"\n{'='*60}\n")
        
        return True
        
    except ValueError as e:
        if "Hugging Face token" in str(e):
            print(f"\n❌ Configuration Error:")
            print(f"   {str(e)}")
            print(f"\n📝 To fix this:")
            print(f"   1. Get your token from: https://huggingface.co/settings/tokens")
            print(f"   2. Update .env file:")
            print(f"      HUGGINGFACE_TOKEN=your_token_here")
            return False
        raise
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False


def test_streaming(patient_id: str):
    """Test streaming summary generation."""
    print(f"\n{'='*60}")
    print(f"Testing Streaming Summary for: {patient_id}")
    print(f"{'='*60}\n")
    
    try:
        # Fetch patient context
        print("Fetching patient context...")
        context = fetch_patient_context(patient_id)
        
        # Initialize client
        client = MedGemmaClient()
        
        # Generate streaming summary
        print("\nGenerating streaming summary...\n")
        print(f"{'='*60}")
        
        for chunk in client.generate_summary_stream(context):
            print(chunk, end='', flush=True)
        
        print(f"\n{'='*60}\n")
        
        return True
        
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Test MedGemma integration")
    parser.add_argument("--patient-id", default="pat-001", help="Patient ID to test")
    parser.add_argument("--streaming", action="store_true", help="Test streaming mode")
    args = parser.parse_args()
    
    print("\n" + "="*60)
    print("MedGemma Hugging Face Integration Test")
    print("Model: google/medgemma-1.5-4b-it")
    print("="*60)
    
    if args.streaming:
        success = test_streaming(args.patient_id)
    else:
        success = test_medgemma_integration(args.patient_id)
    
    if success:
        print("\n✓ Test completed successfully")
    else:
        print("\n✗ Test failed")
        sys.exit(1)
