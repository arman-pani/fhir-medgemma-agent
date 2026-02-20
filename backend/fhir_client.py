"""
Client for direct interaction with FHIR server.
Replaces the previous MCP-based client.
"""

import os
import logging
from typing import List, Dict, Any, Optional
import httpx
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
FHIR_SERVER_URL = os.getenv('FHIR_SERVER_URL', 'http://localhost:8080/fhir')
ENABLE_AUDIT_LOGGING = os.getenv('ENABLE_AUDIT_LOGGING', 'true').lower() == 'true'


class FHIRClient:
    """Client for direct FHIR server interaction."""
    
    def __init__(self, base_url: str = FHIR_SERVER_URL):
        self.base_url = base_url.rstrip('/')
        self.client = httpx.Client(timeout=30.0)
        
    def _log_request(self, method: str, url: str, params: Optional[Dict] = None):
        """Audit log for FHIR requests."""
        if ENABLE_AUDIT_LOGGING:
            logger.info(f"FHIR Request: {method} {url} | Params: {params}")
    
    def search_resource(self, resource_type: str, search_params: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Search for FHIR resources directly.
        
        Args:
            resource_type: FHIR resource type (e.g., 'Condition', 'Patient')
            search_params: Dictionary of search parameters (e.g., {'patient': '123'})
            
        Returns:
            List of resource dictionaries
        """
        url = f"{self.base_url}/{resource_type}"
        params = search_params or {}
        
        self._log_request("GET", url, params)
        
        try:
            response = self.client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            # FHIR search returns a Bundle; we need to extract 'entry' -> 'resource'
            if not data or "entry" not in data:
                return []
            
            return [entry.get("resource", {}) for entry in data.get("entry", [])]
            
        except Exception as e:
            logger.error(f"FHIR search failed for {resource_type}: {e}")
            return []

    def get_patient_manifest(self, patient_id: str) -> Dict[str, Any]:
        """
        Check which FHIR resources have data for the patient.
        Returns a dictionary of counts/presence.
        """
        manifest = {}
        resource_types = [
            "Condition", "MedicationStatement", "AllergyIntolerance", 
            "Procedure", "Observation", "Encounter"
        ]
        
        for resource in resource_types:
            # Check availability (limit 1 for speed)
            params = {"patient": patient_id, "_count": 1}
            data = self.search_resource(resource, params)
            if data:
                # If we got at least one, we count specific/total if possible, or just mark present
                # To get exact total, we'd need another query with _summary=count, or just accept presence
                manifest[resource] = ["Data Available"] 
                
        return manifest


# Helper function for backward compatibility/ease of use
def get_patient_manifest(patient_id: str) -> dict:
    client = FHIRClient()
    return client.get_patient_manifest(patient_id)
