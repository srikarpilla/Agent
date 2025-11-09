#!/bin/bash

# Healthcare Provider Validation System - Setup Script
# Automates installation and initial configuration

echo "================================================================"
echo "   Healthcare Provider Validation System - Setup"
echo "================================================================"
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# Check if Python 3.8+
required_version="3.8"
if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then 
    echo "❌ Error: Python 3.8 or higher is required"
    exit 1
fi
echo "✅ Python version OK"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

if [ $? -eq 0 ]; then
    echo "✅ Virtual environment created"
else
    echo "❌ Failed to create virtual environment"
    exit 1
fi
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1
echo "✅ Pip upgraded"
echo ""

# Install Python dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Python dependencies installed"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi
echo ""

# Check for system dependencies
echo "Checking system dependencies..."

# Check for Tesseract
if command -v tesseract &> /dev/null; then
    tesseract_version=$(tesseract --version 2>&1 | head -n1)
    echo "✅ Tesseract OCR: $tesseract_version"
else
    echo "⚠️  Tesseract OCR not found"
    echo "   Install with:"
    echo "   - Ubuntu/Debian: sudo apt-get install tesseract-ocr"
    echo "   - macOS: brew install tesseract"
    echo "   - Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki"
fi

# Check for Poppler (pdftoppm)
if command -v pdftoppm &> /dev/null; then
    echo "✅ Poppler utils installed"
else
    echo "⚠️  Poppler utils not found"
    echo "   Install with:"
    echo "   - Ubuntu/Debian: sudo apt-get install poppler-utils"
    echo "   - macOS: brew install poppler"
    echo "   - Windows: Download from http://blog.alivate.com.au/poppler-windows/"
fi
echo ""

# Create directory structure
echo "Creating directory structure..."
mkdir -p data
mkdir -p pdfs
mkdir -p reports
echo "✅ Directories created"
echo ""

# Generate sample data
echo "Generating sample provider data..."
python3 main.py --generate-data 200 > /dev/null 2>&1

if [ $? -eq 0 ]; then
    echo "✅ Sample data generated:"
    echo "   - data/synthetic_providers.csv"
    echo "   - data/synthetic_providers.json"
else
    echo "⚠️  Could not generate sample data (non-critical)"
fi
echo ""

# Create default config
if [ ! -f "config.json" ]; then
    echo "Creating default configuration..."
    cat > config.json << 'EOF'
{
  "data_validation": {
    "npi_api_timeout": 10,
    "max_retries": 3
  },
  "enrichment": {
    "enable_web_scraping": false,
    "enable_google_maps": false
  },
  "qa": {
    "min_confidence": 0.7,
    "priority_threshold": 0.5
  },
  "directory": {},
  "pipeline": {
    "enable_npi_validation": true,
    "enable_enrichment": false,
    "enable_qa": true,
    "max_workers": 5,
    "timeout_seconds": 300
  }
}
EOF
    echo "✅ Default configuration created (config.json)"
else
    echo "ℹ️  Configuration file already exists"
fi
echo ""

# Run quick test
echo "Running quick system test..."
python3 << 'PYTHON_TEST'
import sys
try:
    from agents import DataValidationAgent, ProviderProfile
    from orchestrator import ProviderValidationOrchestrator
    from data_generator import SyntheticDataGenerator
    
    # Create test provider
    gen = SyntheticDataGenerator()
    providers = gen.generate_providers(1)
    
    # Initialize orchestrator
    orchestrator = ProviderValidationOrchestrator()
    
    print("✅ All modules loaded successfully")
    sys.exit(0)
except Exception as e:
    print(f"❌ Module test failed: {e}")
    sys.exit(1)
PYTHON_TEST

if [ $? -eq 0 ]; then
    echo ""
else
    echo "⚠️  System test encountered issues"
    echo ""
fi

# Print success message
echo "================================================================"
echo "   Setup Complete! 🎉"
echo "================================================================"
echo ""
echo "Quick Start:"
echo "  1. Activate environment:  source venv/bin/activate"
echo "  2. Run web dashboard:     python dashboard.py"
echo "  3. Open browser:          http://localhost:5000"
echo ""
echo "Or run CLI commands:"
echo "  python main.py --flow 1        # Contact validation"
echo "  python main.py --flow 2        # Credential verification"
echo "  python main.py --flow 3        # Quality assessment"
echo "  python main.py --all-flows     # Run all three"
echo ""
echo "Optional: Set OpenAI API key for PDF extraction"
echo "  export OPENAI_API_KEY='your-key-here'"
echo ""
echo "Documentation: README.md"
echo "================================================================"