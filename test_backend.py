"""
Test script for FHIR MCP backend integration.
Tests the MCP client and verifies data retrieval.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.mcp_client import fetch_patient_context


def test_patient_context(patient_id: str):
    """Test fetching patient context via MCP."""
    print(f"\n{'='*60}")
    print(f"Testing Patient Context for: {patient_id}")
    print(f"{'='*60}\n")
    
    try:
        context = fetch_patient_context(patient_id)
        
        print(f"✓ Successfully fetched patient context")
        print(f"\nPatient ID: {context.patient_id}")
        print(f"Chronic Conditions: {len(context.chronic_conditions)}")
        print(f"Medications: {len(context.medications)}")
        print(f"Allergies: {len(context.allergies)}")
        print(f"Procedures: {len(context.procedures)}")
        print(f"Observations: {len(context.recent_observations)}")
        print(f"Encounters: {len(context.encounters)}")
        
        if context.is_empty():
            print(f"\n⚠️  Warning: No clinical data found for patient {patient_id}")
        else:
            print(f"\n✓ Patient has clinical data")
            
            # Show some sample data
            if context.chronic_conditions:
                print(f"\nSample Conditions:")
                for cond in context.chronic_conditions[:3]:
                    print(f"  - {cond.name} ({cond.clinical_status})")
            
            if context.medications:
                print(f"\nSample Medications:")
                for med in context.medications[:3]:
                    print(f"  - {med.name} ({med.status})")
        
        return True
        
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False


if __name__ == "__main__":
    # Test with known patient IDs
    patient_ids = ["pat-001", "pat-002", "pat-003"]
    
    print("\n" + "="*60)
    print("FHIR MCP Backend Integration Test")
    print("="*60)
    
    results = []
    for patient_id in patient_ids:
        success = test_patient_context(patient_id)
        results.append((patient_id, success))
    
    # Summary
    print(f"\n{'='*60}")
    print("Test Summary")
    print(f"{'='*60}\n")
    
    for patient_id, success in results:
        status = "✓ PASS" if success else "✗ FAIL"
        print(f"{patient_id}: {status}")
    
    total_passed = sum(1 for _, success in results if success)
    print(f"\nTotal: {total_passed}/{len(results)} tests passed")
