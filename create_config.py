"""
Quick test to verify all modules can be imported
Run this before running the main application
"""

import sys

print("Testing module imports...")
print("-" * 60)

try:
    print("✓ Testing agents module...")
    from agents import (
        DataValidationAgent,
        InformationEnrichmentAgent,
        QualityAssuranceAgent,
        DirectoryManagementAgent,
        ProviderProfile,
        ValidationResult
    )
    print("  ✅ agents module OK")
except Exception as e:
    print(f"  ❌ agents module failed: {e}")
    sys.exit(1)

try:
    print("✓ Testing provider_pdf_extractor module...")
    from provider_pdf_extractor import ProviderPDFExtractor, ExtractedProviderData, BatchPDFProcessor
    print("  ✅ provider_pdf_extractor module OK")
except Exception as e:
    print(f"  ❌ provider_pdf_extractor module failed: {e}")
    sys.exit(1)

try:
    print("✓ Testing orchestrator module...")
    from orchestrator import ProviderValidationOrchestrator, ValidationFlow
    print("  ✅ orchestrator module OK")
except Exception as e:
    print(f"  ❌ orchestrator module failed: {e}")
    sys.exit(1)

try:
    print("✓ Testing data_generator module...")
    from data_generator import SyntheticDataGenerator, ScenarioGenerator
    print("  ✅ data_generator module OK")
except Exception as e:
    print(f"  ❌ data_generator module failed: {e}")
    sys.exit(1)

print("-" * 60)
print("\n✅ All modules imported successfully!")
print("\nQuick functionality test...")

try:
    # Test data generation
    gen = SyntheticDataGenerator(error_rate=0.3)
    providers = gen.generate_providers(5)
    print(f"✅ Generated {len(providers)} test providers")
    
    # Test orchestrator initialization
    orchestrator = ProviderValidationOrchestrator()
    print("✅ Orchestrator initialized")
    
    # Test agent initialization
    validator = DataValidationAgent()
    print("✅ Data validation agent initialized")
    
    print("\n" + "="*60)
    print("🎉 System is ready to use!")
    print("="*60)
    print("\nYou can now run:")
    print("  python main.py --generate-data 200")
    print("  python main.py --flow 1")
    print("  python dashboard.py")
    
except Exception as e:
    print(f"\n❌ Functionality test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)"""
Create default configuration file
"""

import json
import os

config = {
    "data_validation": {
        "npi_api_timeout": 10,
        "max_retries": 3
    },
    "enrichment": {
        "enable_web_scraping": False,
        "enable_google_maps": False
    },
    "qa": {
        "min_confidence": 0.7,
        "priority_threshold": 0.5
    },
    "directory": {},
    "pipeline": {
        "enable_npi_validation": True,
        "enable_enrichment": False,
        "enable_qa": True,
        "max_workers": 5,
        "timeout_seconds": 300
    }
}

# Create config file
with open('config.json', 'w') as f:
    json.dump(config, f, indent=2)

print("✅ Created config.json")

# Create directories
os.makedirs('data', exist_ok=True)
os.makedirs('pdfs', exist_ok=True)
os.makedirs('reports', exist_ok=True)

print("✅ Created directories: data/, pdfs/, reports/")
print("\n📝 Configuration file created successfully!")
print("You can now run: python test_setup.py")