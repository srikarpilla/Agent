"""
Provider Validation Orchestrator
Coordinates multi-agent workflow for provider data validation
"""

import time
import logging
from typing import List, Dict, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass

from agents import (
    DataValidationAgent,
    InformationEnrichmentAgent,
    QualityAssuranceAgent,
    DirectoryManagementAgent,
    ProviderProfile,
    ValidationResult
)
from provider_pdf_extractor import ProviderPDFExtractor, ExtractedProviderData


logger = logging.getLogger(__name__)


@dataclass
class ValidationPipeline:
    """Configuration for validation pipeline"""
    enable_npi_validation: bool = True
    enable_enrichment: bool = True
    enable_qa: bool = True
    max_workers: int = 5
    timeout_seconds: int = 300


class ProviderValidationOrchestrator:
    """
    Main orchestrator coordinating all agents for provider validation workflow
    Implements parallel processing and error handling
    """
    
    def __init__(
        self,
        config: Dict = None,
        openai_api_key: Optional[str] = None
    ):
        self.config = config or {}
        
        # Initialize all agents with safe config access
        self.data_validator = DataValidationAgent(self.config.get('data_validation', {}))
        self.info_enricher = InformationEnrichmentAgent(self.config.get('enrichment', {}))
        self.qa_agent = QualityAssuranceAgent(self.config.get('qa', {}))
        self.directory_manager = DirectoryManagementAgent(self.config.get('directory', {}))
        self.pdf_extractor = ProviderPDFExtractor(openai_api_key)
        
        # Pipeline configuration
        pipeline_config = self.config.get('pipeline', {})
        self.pipeline_config = ValidationPipeline(**pipeline_config) if pipeline_config else ValidationPipeline()
        
        logger.info("ProviderValidationOrchestrator initialized with all agents")
    
    def validate_provider_batch(
        self,
        providers: List[ProviderProfile],
        pdf_directory: Optional[str] = None
    ) -> Dict:
        """
        Main entry point: Validate a batch of providers
        Returns comprehensive validation report
        """
        start_time = time.time()
        
        logger.info(f"Starting validation for {len(providers)} providers")
        
        # Step 1: Extract data from PDFs if provided
        if pdf_directory:
            logger.info(f"Extracting data from PDFs in {pdf_directory}")
            pdf_data = self._extract_pdf_data(pdf_directory)
            providers = self._merge_pdf_data(providers, pdf_data)
        
        # Step 2: Parallel validation of all providers
        logger.info("Running validation agents...")
        validation_results = self._run_parallel_validation(providers)
        
        # Step 3: Enrich provider data
        if self.pipeline_config.enable_enrichment:
            logger.info("Running enrichment agent...")
            enrichment_data = self._run_enrichment(providers)
        else:
            enrichment_data = {}
        
        # Step 4: Quality assurance
        if self.pipeline_config.enable_qa:
            logger.info("Running quality assurance...")
            quality_assessments = self._run_quality_assessment(
                providers,
                validation_results
            )
        else:
            quality_assessments = {}
        
        # Step 5: Generate final report
        logger.info("Generating validation report...")
        report = self.directory_manager.generate_validation_report(
            providers,
            validation_results,
            quality_assessments
        )
        
        # Add timing information
        elapsed_time = time.time() - start_time
        report['processing_time'] = {
            'total_seconds': round(elapsed_time, 2),
            'providers_per_second': round(len(providers) / elapsed_time, 2)
        }
        
        logger.info(f"Validation completed in {elapsed_time:.2f} seconds")
        
        return report
    
    def _extract_pdf_data(self, pdf_directory: str) -> List[ExtractedProviderData]:
        """Extract provider data from PDF directory"""
        from provider_pdf_extractor import BatchPDFProcessor
        
        processor = BatchPDFProcessor(self.pdf_extractor)
        results = processor.process_directory(pdf_directory)
        
        # Log extraction stats
        extraction_report = processor.generate_extraction_report(results)
        logger.info(f"PDF Extraction Report: {extraction_report}")
        
        return results
    
    def _merge_pdf_data(
        self,
        providers: List[ProviderProfile],
        pdf_data: List[ExtractedProviderData]
    ) -> List[ProviderProfile]:
        """
        Merge extracted PDF data with existing provider profiles
        Prioritizes PDF data if confidence is high
        """
        if not pdf_data:
            return providers
        
        # For simplicity, assume same order or use matching logic
        merged = []
        
        for i, provider in enumerate(providers):
            if i < len(pdf_data):
                extracted = pdf_data[i]
                
                # Update fields if PDF confidence is high
                if extracted.confidence_score > 0.7:
                    if extracted.npi:
                        provider.npi = extracted.npi
                    if extracted.phone:
                        provider.phone = extracted.phone
                    if extracted.address:
                        provider.address = extracted.address
                    if extracted.specialty:
                        provider.specialty = extracted.specialty
                    if extracted.email:
                        provider.email = extracted.email
                    if extracted.license_number:
                        provider.license_number = extracted.license_number
            
            merged.append(provider)
        
        return merged
    
    def _run_parallel_validation(
        self,
        providers: List[ProviderProfile]
    ) -> Dict[str, List[ValidationResult]]:
        """
        Run validation for all providers in parallel
        Returns dict of provider_id -> validation results
        """
        all_results = {}
        
        with ThreadPoolExecutor(max_workers=self.pipeline_config.max_workers) as executor:
            # Submit all validation tasks
            future_to_provider = {
                executor.submit(self._validate_single_provider, provider): provider
                for provider in providers
            }
            
            # Collect results as they complete
            for future in as_completed(future_to_provider):
                provider = future_to_provider[future]
                try:
                    results = future.result(timeout=30)
                    all_results[provider.provider_id] = results
                except Exception as e:
                    logger.error(f"Validation failed for {provider.provider_id}: {e}")
                    all_results[provider.provider_id] = []
        
        return all_results
    
    def _validate_single_provider(
        self,
        provider: ProviderProfile
    ) -> List[ValidationResult]:
        """Validate a single provider using validation agent"""
        results = []
        
        # NPI validation (primary source)
        if self.pipeline_config.enable_npi_validation:
            try:
                npi_results = self.data_validator.validate_npi(provider)
                results.extend(npi_results)
            except Exception as e:
                logger.error(f"NPI validation error for {provider.provider_id}: {e}")
        
        # Phone validation
        if provider.phone:
            try:
                is_valid, formatted, confidence = self.data_validator.validate_phone_number(
                    provider.phone
                )
                
                from agents import ValidationStatus, DataSource
                from datetime import datetime
                
                results.append(ValidationResult(
                    provider_id=provider.provider_id,
                    field_name='phone_format',
                    original_value=provider.phone,
                    validated_value=formatted,
                    confidence_score=confidence,
                    status=ValidationStatus.VERIFIED if is_valid else ValidationStatus.NEEDS_REVIEW,
                    data_source=DataSource.MANUAL_INPUT,
                    validation_timestamp=datetime.now().isoformat(),
                    notes="Phone number format validation"
                ))
            except Exception as e:
                logger.error(f"Phone validation error: {e}")
        
        return results
    
    def _run_enrichment(
        self,
        providers: List[ProviderProfile]
    ) -> Dict[str, Dict]:
        """Run enrichment for all providers"""
        enrichment_data = {}
        
        for provider in providers:
            try:
                enriched = self.info_enricher.enrich_provider_data(provider)
                enrichment_data[provider.provider_id] = enriched
            except Exception as e:
                logger.error(f"Enrichment error for {provider.provider_id}: {e}")
                enrichment_data[provider.provider_id] = {}
        
        return enrichment_data
    
    def _run_quality_assessment(
        self,
        providers: List[ProviderProfile],
        validation_results: Dict[str, List[ValidationResult]]
    ) -> Dict[str, Dict]:
        """Run quality assessment for all providers"""
        assessments = {}
        
        for provider in providers:
            try:
                results = validation_results.get(provider.provider_id, [])
                assessment = self.qa_agent.assess_validation_quality(
                    provider,
                    results
                )
                assessments[provider.provider_id] = assessment
            except Exception as e:
                logger.error(f"QA error for {provider.provider_id}: {e}")
                assessments[provider.provider_id] = {
                    'provider_id': provider.provider_id,
                    'overall_confidence': 0.0,
                    'recommendation': 'URGENT_REVIEW',
                    'flags': [f'QA Error: {str(e)}']
                }
        
        return assessments
    
    def generate_provider_emails(
        self,
        providers: List[ProviderProfile],
        quality_assessments: Dict[str, Dict]
    ) -> List[str]:
        """
        Generate email notifications for providers requiring attention
        Returns list of email texts
        """
        emails = []
        
        for provider in providers:
            assessment = quality_assessments.get(provider.provider_id, {})
            
            # Only generate emails for providers needing review
            recommendation = assessment.get('recommendation', '')
            if recommendation in ['URGENT_REVIEW', 'MANUAL_REVIEW']:
                email = self.directory_manager.generate_email_notification(
                    provider,
                    assessment
                )
                emails.append(email)
        
        return emails
    
    def export_report(self, report: Dict, output_path: str) -> None:
        """Export report to JSON file"""
        import json
        
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"Report exported to {output_path}")


class ValidationFlow:
    """
    Implements specific validation flows as defined in requirements
    """
    
    def __init__(self, orchestrator: ProviderValidationOrchestrator):
        self.orchestrator = orchestrator
    
    def flow_1_contact_validation(
        self,
        providers: List[ProviderProfile]
    ) -> Dict:
        """
        Flow 1: Automated Provider Contact Information Validation
        Daily batch processing for contact accuracy
        """
        logger.info("=== Flow 1: Contact Information Validation ===")
        
        # Configure pipeline for contact validation focus
        config = {
            'pipeline': {
                'enable_npi_validation': True,
                'enable_enrichment': False,  # Skip for speed
                'enable_qa': True,
                'max_workers': 10
            }
        }
        
        start_time = time.time()
        
        # Run validation
        report = self.orchestrator.validate_provider_batch(providers)
        
        # Add flow-specific metrics
        report['flow'] = 'contact_validation'
        report['flow_metrics'] = {
            'contact_fields_validated': ['phone', 'address', 'npi'],
            'processing_time_seconds': time.time() - start_time,
            'meets_sla': (time.time() - start_time) < 300  # 5 min SLA
        }
        
        return report
    
    def flow_2_credential_verification(
        self,
        new_providers: List[ProviderProfile]
    ) -> Dict:
        """
        Flow 2: New Provider Credential Verification and Onboarding
        Comprehensive verification for network inclusion
        """
        logger.info("=== Flow 2: Credential Verification ===")
        
        # Enable full pipeline for thorough verification
        config = {
            'pipeline': {
                'enable_npi_validation': True,
                'enable_enrichment': True,
                'enable_qa': True,
                'max_workers': 5
            }
        }
        
        start_time = time.time()
        
        # Run validation
        report = self.orchestrator.validate_provider_batch(new_providers)
        
        # Generate credentialing recommendations
        credentialing_summary = self._generate_credentialing_summary(report)
        
        report['flow'] = 'credential_verification'
        report['credentialing_summary'] = credentialing_summary
        report['flow_metrics'] = {
            'verification_depth': 'comprehensive',
            'processing_time_seconds': time.time() - start_time
        }
        
        return report
    
    def flow_3_directory_quality_assessment(
        self,
        all_providers: List[ProviderProfile]
    ) -> Dict:
        """
        Flow 3: Provider Directory Quality Assessment and Improvement
        Weekly quality assessment of entire directory
        """
        logger.info("=== Flow 3: Directory Quality Assessment ===")
        
        start_time = time.time()
        
        # Run comprehensive validation
        report = self.orchestrator.validate_provider_batch(all_providers)
        
        # Generate quality dashboard data
        quality_dashboard = self._generate_quality_dashboard(report)
        
        report['flow'] = 'quality_assessment'
        report['quality_dashboard'] = quality_dashboard
        report['flow_metrics'] = {
            'assessment_type': 'full_directory',
            'total_providers_assessed': len(all_providers),
            'processing_time_seconds': time.time() - start_time
        }
        
        return report
    
    def _generate_credentialing_summary(self, report: Dict) -> Dict:
        """Generate summary for credentialing committee"""
        prioritized = report.get('prioritized_reviews', [])
        
        # Categorize providers
        approved = []
        needs_review = []
        rejected = []
        
        for review in prioritized:
            if review['recommendation'] == 'AUTO_APPROVE':
                approved.append(review)
            elif review['recommendation'] in ['MANUAL_REVIEW', 'STANDARD_REVIEW']:
                needs_review.append(review)
            else:
                rejected.append(review)
        
        return {
            'recommended_for_approval': len(approved),
            'requires_committee_review': len(needs_review),
            'not_recommended': len(rejected),
            'approval_rate': round(len(approved) / len(prioritized) * 100, 2) if prioritized else 0,
            'top_concerns': self._extract_top_concerns(needs_review + rejected)
        }
    
    def _generate_quality_dashboard(self, report: Dict) -> Dict:
        """Generate executive dashboard data"""
        metrics = report.get('metrics', {})
        summary = report.get('summary', {})
        
        return {
            'overall_accuracy': metrics.get('average_confidence', 0) * 100,
            'providers_needing_update': summary.get('needs_review', 0) + summary.get('failed', 0),
            'data_completeness': self._calculate_completeness(report),
            'trend_indicators': {
                'improving_fields': [],
                'declining_fields': []
            },
            'top_priorities': report.get('prioritized_reviews', [])[:10]
        }
    
    def _calculate_completeness(self, report: Dict) -> float:
        """Calculate overall data completeness percentage"""
        field_accuracy = report.get('metrics', {}).get('field_accuracy', {})
        
        if not field_accuracy:
            return 0.0
        
        return round(sum(field_accuracy.values()) / len(field_accuracy), 2)
    
    def _extract_top_concerns(self, reviews: List[Dict]) -> List[str]:
        """Extract most common concerns from review list"""
        all_flags = []
        for review in reviews:
            all_flags.extend(review.get('flags', []))
        
        # Count frequency
        flag_counts = {}
        for flag in all_flags:
            flag_counts[flag] = flag_counts.get(flag, 0) + 1
        
        # Sort by frequency
        sorted_flags = sorted(flag_counts.items(), key=lambda x: x[1], reverse=True)
        
        return [flag for flag, count in sorted_flags[:5]]