"""
Automated installation and setup script
Handles all dependencies and configuration
"""

import subprocess
import sys
import os
import json

def print_header(text):
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70 + "\n")

def install_package(package):
    """Install a Python package"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package, "-q"])
        return True
    except subprocess.CalledProcessError:
        return False

def main():
    print_header("Healthcare Provider Validation System - Installation")
    
    print("Step 1: Installing core dependencies...")
    print("-" * 70)
    
    core_packages = [
        "requests",
        "beautifulsoup4", 
        "phonenumbers",
        "python-dateutil",
        "flask",
        "pandas",
        "numpy"
    ]
    
    failed = []
    for package in core_packages:
        print(f"  Installing {package}...", end=" ")
        if install_package(package):
            print("✅")
        else:
            print("❌")
            failed.append(package)
    
    if failed:
        print(f"\n⚠️  Some packages failed to install: {', '.join(failed)}")
        print("You may need to install them manually:")
        print(f"  pip install {' '.join(failed)}")
    else:
        print("\n✅ All core dependencies installed successfully!")
    
    print("\nStep 2: Installing optional dependencies...")
    print("-" * 70)
    
    optional_packages = [
        ("Pillow", "Image processing for PDFs"),
        ("openai", "VLM-based PDF extraction")
    ]
    
    for package, description in optional_packages:
        print(f"  Installing {package} ({description})...", end=" ")
        if install_package(package):
            print("✅")
        else:
            print("⚠️  (Optional - system will work without it)")
    
    print("\nStep 3: Creating directory structure...")
    print("-" * 70)
    
    directories = ['data', 'pdfs', 'reports']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"  ✅ Created {directory}/")
    
    print("\nStep 4: Creating configuration file...")
    print("-" * 70)
    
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
    
    if not os.path.exists('config.json'):
        with open('config.json', 'w') as f:
            json.dump(config, f, indent=2)
        print("  ✅ Created config.json")
    else:
        print("  ℹ️  config.json already exists (skipping)")
    
    print("\nStep 5: Verifying installation...")
    print("-" * 70)
    
    try:
        # Test imports
        print("  Testing module imports...", end=" ")
        from agents import DataValidationAgent, ProviderProfile
        from orchestrator import ProviderValidationOrchestrator
        from data_generator import SyntheticDataGenerator
        print("✅")
        
        # Test basic functionality
        print("  Testing basic functionality...", end=" ")
        gen = SyntheticDataGenerator()
        providers = gen.generate_providers(2)
        orchestrator = ProviderValidationOrchestrator()
        print("✅")
        
        print("\n✅ Installation verified successfully!")
        
    except Exception as e:
        print(f"❌\n  Error: {e}")
        print("\n  This might be a temporary issue. Try running:")
        print("    python test_setup.py")
        return False
    
    print_header("Installation Complete! 🎉")
    
    print("Quick Start Guide:")
    print("-" * 70)
    print("\n1. Generate test data:")
    print("   python main.py --generate-data 200")
    print("\n2. Run a validation flow:")
    print("   python main.py --flow 1")
    print("\n3. Start the web dashboard:")
    print("   python dashboard.py")
    print("   Then open: http://localhost:5000")
    print("\n4. Run all three flows:")
    print("   python main.py --all-flows")
    
    print("\n" + "="*70)
    print("\n📚 For more information, see:")
    print("   - README.md (Full documentation)")
    print("   - FIXES.md (Troubleshooting)")
    print("   - QUICK_REFERENCE.md (Command cheat sheet)")
    
    print("\n⚠️  Optional: PDF Processing")
    print("-" * 70)
    print("For PDF extraction features, you'll need:")
    print("  1. Tesseract OCR: https://github.com/UB-Mannheim/tesseract/wiki")
    print("  2. Poppler: http://blog.alivate.com.au/poppler-windows/")
    print("\nNote: PDF features are optional - the system works great without them!")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Installation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Installation failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)