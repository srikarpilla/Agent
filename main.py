"""
Healthcare Provider Validation System - Main Application
Entry point for running validation workflows
"""

import os
import sys
import json
import logging
import argparse
from datetime import datetime
from typing import Optional

from orchestrator import ProviderValidationOrchestrator, ValidationFlow
from data_generator import SyntheticDataGenerator, ScenarioGenerator, create_sample_csv, create_sample_json
from agents import ProviderProfile


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('provider_validation.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class ProviderValidationApp:
    """Main application class"""
    
    def __init__(self, openai_api_key: Optional[str] = None):
        self.openai_api_key = openai_api_key or os.getenv('OPENAI_API_KEY')
        
        # Initialize orchestrator
        config = self._load_config()
        self.orchestrator = ProviderValidationOrchestrator(
            config=config,
            openai_api_key=self.openai_api_key
        )
        
        # Initialize validation flows
        self.flows = ValidationFlow(self.orchestrator)
        
        logger.info("Provider Validation System initialized")
    
    def _load_config(self) -> dict:
        """Load configuration from file or use defaults"""
        config_file = 'config.json'
        
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                return json.load(f)
        
        # Default configuration
        return {
            'data_validation': {
                'npi_api_timeout': 10,
                'max_retries': 3
            },
            'enrichment': {
                'enable_web_scraping': False,  # Disable for demo
                'enable_google_maps': False
            },
            'qa': {
                'min_confidence': 0.7,
                'priority_threshold': 0.5
            },
            'directory': {},
            'pipeline': {
                'enable_npi_validation': True,
                'enable_enrichment': False,
                'enable_qa': True,
                'max_workers': 5,
                'timeout_seconds': 300
            }
        }
    
    def run_demo_flow_1(self):
        """
        Demo: Flow 1 - Contact Information Validation
        200 providers, focus on speed and accuracy
        """
        logger.info("\n" + "="*80)
        logger.info("DEMO: Flow 1 - Automated Contact Information Validation")
        logger.info("="*80)
        
        # Generate test data
        scenario_gen = ScenarioGenerator()
        providers = scenario_gen.scenario_daily_contact_validation()
        
        logger.info(f"Generated {len(providers)} provider profiles for validation")
        
        # Run validation
        report = self.flows.flow_1_contact_validation(providers)
        
        # Save results
        output_file = f"reports/flow1_contact_validation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        os.makedirs('reports', exist_ok=True)
        
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        # Print summary
        self._print_summary(report)
        
        logger.info(f"\nFull report saved to: {output_file}")
        
        return report
    
    def run_demo_flow_2(self):
        """
        Demo: Flow 2 - Credential Verification
        25 new providers, comprehensive verification
        """
        logger.info("\n" + "="*80)
        logger.info("DEMO: Flow 2 - New Provider Credential Verification")
        logger.info("="*80)
        
        # Generate test data
        scenario_gen = ScenarioGenerator()
        providers = scenario_gen.scenario_new_provider_onboarding()
        
        logger.info(f"Processing {len(providers)} new provider applications")
        
        # Run validation
        report = self.flows.flow_2_credential_verification(providers)
        
        # Save results
        output_file = f"reports/flow2_credential_verification_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        os.makedirs('reports', exist_ok=True)
        
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        # Print summary
        self._print_summary(report)
        
        # Print credentialing recommendations
        if 'credentialing_summary' in report:
            self._print_credentialing_summary(report['credentialing_summary'])
        
        logger.info(f"\nFull report saved to: {output_file}")
        
        return report
    
    def run_demo_flow_3(self):
        """
        Demo: Flow 3 - Directory Quality Assessment
        500 providers, full directory analysis
        """
        logger.info("\n" + "="*80)
        logger.info("DEMO: Flow 3 - Directory Quality Assessment")
        logger.info("="*80)
        
        # Generate test data
        scenario_gen = ScenarioGenerator()
        providers = scenario_gen.scenario_directory_quality_assessment()
        
        logger.info(f"Assessing quality of {len(providers)} provider records")
        
        # Run validation
        report = self.flows.flow_3_directory_quality_assessment(providers)
        
        # Save results
        output_file = f"reports/flow3_quality_assessment_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        os.makedirs('reports', exist_ok=True)
        
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        # Print summary
        self._print_summary(report)
        
        # Print quality dashboard
        if 'quality_dashboard' in report:
            self._print_quality_dashboard(report['quality_dashboard'])
        
        logger.info(f"\nFull report saved to: {output_file}")
        
        return report
    
    def run_custom_validation(self, provider_file: str, pdf_directory: Optional[str] = None):
        """
        Run validation on custom provider data
        """
        logger.info("\n" + "="*80)
        logger.info(f"Running validation on: {provider_file}")
        logger.info("="*80)
        
        # Load providers from file
        providers = self._load_providers_from_file(provider_file)
        
        logger.info(f"Loaded {len(providers)} providers")
        
        # Run validation
        report = self.orchestrator.validate_provider_batch(
            providers,
            pdf_directory=pdf_directory
        )
        
        # Save results
        output_file = f"reports/custom_validation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        os.makedirs('reports', exist_ok=True)
        
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        # Print summary
        self._print_summary(report)
        
        logger.info(f"\nFull report saved to: {output_file}")
        
        return report
    
    def _load_providers_from_file(self, filepath: str) -> list:
        """Load providers from JSON or CSV file"""
        import csv
        
        providers = []
        
        if filepath.endswith('.json'):
            with open(filepath, 'r') as f:
                data = json.load(f)
                for item in data:
                    providers.append(ProviderProfile(**item))
        
        elif filepath.endswith('.csv'):
            with open(filepath, 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Clean up empty strings
                    cleaned = {k: v if v else None for k, v in row.items()}
                    providers.append(ProviderProfile(**cleaned))
        
        return providers
    
    def _print_summary(self, report: dict):
        """Print validation summary to console"""
        logger.info("\n" + "="*80)
        logger.info("VALIDATION SUMMARY")
        logger.info("="*80)
        
        summary = report.get('summary', {})
        metrics = report.get('metrics', {})
        processing_time = report.get('processing_time', {})
        
        logger.info(f"\nProviders Processed: {summary.get('total_providers', 0)}")
        logger.info(f"  ✓ Verified:        {summary.get('verified', 0)}")
        logger.info(f"  ⚠ Needs Review:    {summary.get('needs_review', 0)}")
        logger.info(f"  ✗ Failed:          {summary.get('failed', 0)}")
        logger.info(f"  Success Rate:      {summary.get('success_rate', 0):.2f}%")
        
        logger.info(f"\nValidation Metrics:")
        logger.info(f"  Total Validations: {metrics.get('total_validations', 0)}")
        logger.info(f"  Successful:        {metrics.get('successful_validations', 0)}")
        logger.info(f"  Avg Confidence:    {metrics.get('average_confidence', 0):.3f}")
        
        logger.info(f"\nField Accuracy:")
        field_accuracy = metrics.get('field_accuracy', {})
        for field, accuracy in field_accuracy.items():
            logger.info(f"  {field:20s} {accuracy:6.2f}%")
        
        logger.info(f"\nProcessing Time:")
        logger.info(f"  Total Time:        {processing_time.get('total_seconds', 0):.2f} seconds")
        logger.info(f"  Throughput:        {processing_time.get('providers_per_second', 0):.2f} providers/sec")
        
        # Priority reviews
        priority_reviews = report.get('prioritized_reviews', [])
        if priority_reviews:
            logger.info(f"\nTop Priority Reviews ({len(priority_reviews)} total):")
            for i, review in enumerate(priority_reviews[:5], 1):
                logger.info(f"  {i}. {review['name']} - Priority: {review['priority_score']:.2f}")
    
    def _print_credentialing_summary(self, summary: dict):
        """Print credentialing summary"""
        logger.info("\n" + "="*80)
        logger.info("CREDENTIALING SUMMARY")
        logger.info("="*80)
        
        logger.info(f"\nRecommended for Approval: {summary.get('recommended_for_approval', 0)}")
        logger.info(f"Requires Committee Review: {summary.get('requires_committee_review', 0)}")
        logger.info(f"Not Recommended:          {summary.get('not_recommended', 0)}")
        logger.info(f"Approval Rate:            {summary.get('approval_rate', 0):.2f}%")
        
        concerns = summary.get('top_concerns', [])
        if concerns:
            logger.info(f"\nTop Concerns:")
            for i, concern in enumerate(concerns, 1):
                logger.info(f"  {i}. {concern}")
    
    def _print_quality_dashboard(self, dashboard: dict):
        """Print quality dashboard"""
        logger.info("\n" + "="*80)
        logger.info("QUALITY DASHBOARD")
        logger.info("="*80)
        
        logger.info(f"\nOverall Accuracy:      {dashboard.get('overall_accuracy', 0):.2f}%")
        logger.info(f"Providers Need Update: {dashboard.get('providers_needing_update', 0)}")
        logger.info(f"Data Completeness:     {dashboard.get('data_completeness', 0):.2f}%")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Healthcare Provider Validation System'
    )
    
    parser.add_argument(
        '--flow',
        type=int,
        choices=[1, 2, 3],
        help='Run specific demo flow (1=Contact, 2=Credential, 3=Quality)'
    )
    
    parser.add_argument(
        '--all-flows',
        action='store_true',
        help='Run all three demo flows'
    )
    
    parser.add_argument(
        '--custom',
        type=str,
        help='Path to custom provider data file (JSON or CSV)'
    )
    
    parser.add_argument(
        '--pdf-dir',
        type=str,
        help='Directory containing PDF files for extraction'
    )
    
    parser.add_argument(
        '--generate-data',
        type=int,
        metavar='COUNT',
        help='Generate synthetic provider data and save to files'
    )
    
    parser.add_argument(
        '--openai-key',
        type=str,
        help='OpenAI API key for VLM-based PDF extraction'
    )
    
    args = parser.parse_args()
    
    # Initialize app
    app = ProviderValidationApp(openai_api_key=args.openai_key)
    
    # Generate synthetic data if requested
    if args.generate_data:
        logger.info(f"Generating {args.generate_data} synthetic provider records...")
        generator = SyntheticDataGenerator(error_rate=0.3)
        result = generator.generate_with_statistics(args.generate_data)
        
        os.makedirs('data', exist_ok=True)
        create_sample_csv(result['providers'], 'data/synthetic_providers.csv')
        create_sample_json(result['providers'], 'data/synthetic_providers.json')
        
        logger.info(f"\nGeneration Statistics:")
        stats = result['statistics']
        for key, value in stats.items():
            logger.info(f"  {key}: {value}")
        
        return
    
    # Run custom validation
    if args.custom:
        app.run_custom_validation(args.custom, args.pdf_dir)
        return
    
    # Run specific flow
    if args.flow:
        if args.flow == 1:
            app.run_demo_flow_1()
        elif args.flow == 2:
            app.run_demo_flow_2()
        elif args.flow == 3:
            app.run_demo_flow_3()
        return
    
    # Run all flows
    if args.all_flows:
        app.run_demo_flow_1()
        print("\n\n")
        app.run_demo_flow_2()
        print("\n\n")
        app.run_demo_flow_3()
        return
    
    # Default: Show help
    parser.print_help()
    
    logger.info("\n" + "="*80)
    logger.info("Quick Start Examples:")
    logger.info("="*80)
    logger.info("\n1. Run Flow 1 (Contact Validation):")
    logger.info("   python main.py --flow 1")
    logger.info("\n2. Run all demo flows:")
    logger.info("   python main.py --all-flows")
    logger.info("\n3. Generate synthetic data:")
    logger.info("   python main.py --generate-data 200")
    logger.info("\n4. Validate custom data:")
    logger.info("   python main.py --custom data/providers.json")
    logger.info("\n5. Validate with PDF extraction:")
    logger.info("   python main.py --custom data/providers.json --pdf-dir pdfs/ --openai-key YOUR_KEY")


if __name__ == "__main__":
    main()