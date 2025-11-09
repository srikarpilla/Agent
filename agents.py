"""
Healthcare Provider Data Validation System
Multi-Agent Architecture for Automated Provider Directory Management
"""

import re
import json
import logging
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum

import requests
from bs4 import BeautifulSoup
import phonenumbers
from difflib import SequenceMatcher


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ValidationStatus(Enum):
    """Validation status enumeration"""
    VERIFIED = "verified"
    NEEDS_REVIEW = "needs_review"
    FAILED = "failed"
    PENDING = "pending"


class DataSource(Enum):
    """Data source enumeration"""
    NPI_REGISTRY = "npi_registry"
    STATE_BOARD = "state_medical_board"
    PROVIDER_WEBSITE = "provider_website"
    GOOGLE_MAPS = "google_maps"
    MANUAL_INPUT = "manual_input"


@dataclass
class ProviderProfile:
    """Provider profile data structure"""
    provider_id: str
    npi: Optional[str]
    first_name: str
    last_name: str
    specialty: str
    phone: Optional[str]
    address: Optional[str]
    city: Optional[str]
    state: Optional[str]
    zip_code: Optional[str]
    license_number: Optional[str]
    license_state: Optional[str]
    email: Optional[str]
    practice_name: Optional[str]
    
    def to_dict(self):
        return asdict(self)


@dataclass
class ValidationResult:
    """Validation result structure"""
    provider_id: str
    field_name: str
    original_value: Optional[str]
    validated_value: Optional[str]
    confidence_score: float
    status: ValidationStatus
    data_source: DataSource
    validation_timestamp: str
    notes: Optional[str] = None
    
    def to_dict(self):
        result = asdict(self)
        result['status'] = self.status.value
        result['data_source'] = self.data_source.value
        return result


class DataValidationAgent:
    """
    Agent responsible for validating provider data against public sources
    Performs web scraping, API calls, and cross-referencing
    """
    
    def __init__(self, config: Dict = None):
        self.config = config or {}
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        logger.info("DataValidationAgent initialized")
    
    def validate_npi(self, provider: ProviderProfile) -> List[ValidationResult]:
        """
        Validate provider information against NPI Registry
        Uses the official NPPES NPI Registry API
        """
        results = []
        
        try:
            # NPI Registry API endpoint
            url = "https://npiregistry.cms.hhs.gov/api/"
            params = {
                'version': '2.1',
                'first_name': provider.first_name,
                'last_name': provider.last_name,
                'state': provider.state,
                'limit': 5
            }
            
            if provider.npi:
                params['number'] = provider.npi
            
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('result_count', 0) > 0:
                    # Get best match
                    npi_data = data['results'][0]
                    basic_info = npi_data.get('basic', {})
                    addresses = npi_data.get('addresses', [])
                    
                    # Validate NPI
                    if provider.npi:
                        confidence = 1.0 if npi_data['number'] == provider.npi else 0.5
                    else:
                        confidence = 0.9
                    
                    results.append(ValidationResult(
                        provider_id=provider.provider_id,
                        field_name='npi',
                        original_value=provider.npi,
                        validated_value=npi_data['number'],
                        confidence_score=confidence,
                        status=ValidationStatus.VERIFIED if confidence > 0.7 else ValidationStatus.NEEDS_REVIEW,
                        data_source=DataSource.NPI_REGISTRY,
                        validation_timestamp=datetime.now().isoformat(),
                        notes=f"Matched from NPI Registry: {basic_info.get('name', '')}"
                    ))
                    
                    # Validate specialty
                    taxonomies = npi_data.get('taxonomies', [])
                    if taxonomies:
                        primary_taxonomy = taxonomies[0]
                        npi_specialty = primary_taxonomy.get('desc', '')
                        
                        similarity = self._calculate_similarity(
                            provider.specialty or '', 
                            npi_specialty
                        )
                        
                        results.append(ValidationResult(
                            provider_id=provider.provider_id,
                            field_name='specialty',
                            original_value=provider.specialty,
                            validated_value=npi_specialty,
                            confidence_score=similarity,
                            status=ValidationStatus.VERIFIED if similarity > 0.7 else ValidationStatus.NEEDS_REVIEW,
                            data_source=DataSource.NPI_REGISTRY,
                            validation_timestamp=datetime.now().isoformat()
                        ))
                    
                    # Validate address
                    if addresses:
                        practice_address = next(
                            (addr for addr in addresses if addr.get('address_purpose') == 'LOCATION'),
                            addresses[0]
                        )
                        
                        validated_address = self._format_address(practice_address)
                        address_similarity = self._calculate_address_similarity(
                            provider.address or '',
                            validated_address
                        )
                        
                        results.append(ValidationResult(
                            provider_id=provider.provider_id,
                            field_name='address',
                            original_value=provider.address,
                            validated_value=validated_address,
                            confidence_score=address_similarity,
                            status=ValidationStatus.VERIFIED if address_similarity > 0.7 else ValidationStatus.NEEDS_REVIEW,
                            data_source=DataSource.NPI_REGISTRY,
                            validation_timestamp=datetime.now().isoformat()
                        ))
                        
                        # Validate phone
                        phone = practice_address.get('telephone_number')
                        if phone:
                            phone_match = self._validate_phone_match(
                                provider.phone,
                                phone
                            )
                            
                            results.append(ValidationResult(
                                provider_id=provider.provider_id,
                                field_name='phone',
                                original_value=provider.phone,
                                validated_value=self._format_phone(phone),
                                confidence_score=phone_match,
                                status=ValidationStatus.VERIFIED if phone_match > 0.8 else ValidationStatus.NEEDS_REVIEW,
                                data_source=DataSource.NPI_REGISTRY,
                                validation_timestamp=datetime.now().isoformat()
                            ))
                
                else:
                    logger.warning(f"No NPI match found for {provider.first_name} {provider.last_name}")
                    results.append(ValidationResult(
                        provider_id=provider.provider_id,
                        field_name='npi',
                        original_value=provider.npi,
                        validated_value=None,
                        confidence_score=0.0,
                        status=ValidationStatus.FAILED,
                        data_source=DataSource.NPI_REGISTRY,
                        validation_timestamp=datetime.now().isoformat(),
                        notes="No matching provider found in NPI Registry"
                    ))
            
        except Exception as e:
            logger.error(f"NPI validation error for {provider.provider_id}: {e}")
            results.append(ValidationResult(
                provider_id=provider.provider_id,
                field_name='npi',
                original_value=provider.npi,
                validated_value=None,
                confidence_score=0.0,
                status=ValidationStatus.FAILED,
                data_source=DataSource.NPI_REGISTRY,
                validation_timestamp=datetime.now().isoformat(),
                notes=f"Validation error: {str(e)}"
            ))
        
        return results
    
    def validate_phone_number(self, phone: Optional[str], region: str = 'US') -> Tuple[bool, Optional[str], float]:
        """Validate and format phone number"""
        if not phone:
            return False, None, 0.0
        
        try:
            parsed = phonenumbers.parse(phone, region)
            is_valid = phonenumbers.is_valid_number(parsed)
            formatted = phonenumbers.format_number(
                parsed, 
                phonenumbers.PhoneNumberFormat.NATIONAL
            )
            confidence = 1.0 if is_valid else 0.3
            return is_valid, formatted, confidence
        except Exception as e:
            logger.debug(f"Phone validation error: {e}")
            return False, phone, 0.0
    
    def _calculate_similarity(self, str1: str, str2: str) -> float:
        """Calculate similarity score between two strings"""
        if not str1 or not str2:
            return 0.0
        
        return SequenceMatcher(None, str1.lower(), str2.lower()).ratio()
    
    def _calculate_address_similarity(self, addr1: str, addr2: str) -> float:
        """Calculate address similarity with normalization"""
        if not addr1 or not addr2:
            return 0.0
        
        # Normalize addresses
        norm1 = self._normalize_address(addr1)
        norm2 = self._normalize_address(addr2)
        
        return SequenceMatcher(None, norm1, norm2).ratio()
    
    def _normalize_address(self, address: str) -> str:
        """Normalize address for comparison"""
        normalized = address.lower()
        replacements = {
            'street': 'st', 'avenue': 'ave', 'road': 'rd',
            'drive': 'dr', 'boulevard': 'blvd', 'suite': 'ste'
        }
        for old, new in replacements.items():
            normalized = normalized.replace(old, new)
        
        return re.sub(r'\s+', ' ', normalized).strip()
    
    def _format_address(self, address_data: Dict) -> str:
        """Format address from NPI data"""
        parts = [
            address_data.get('address_1', ''),
            address_data.get('address_2', ''),
            address_data.get('city', ''),
            address_data.get('state', ''),
            address_data.get('postal_code', '')
        ]
        return ', '.join(filter(None, parts))
    
    def _format_phone(self, phone: str) -> str:
        """Format phone number consistently"""
        digits = re.sub(r'\D', '', phone)
        if len(digits) == 10:
            return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
        return phone
    
    def _validate_phone_match(self, phone1: Optional[str], phone2: Optional[str]) -> float:
        """Compare two phone numbers"""
        if not phone1 or not phone2:
            return 0.0
        
        digits1 = re.sub(r'\D', '', phone1)
        digits2 = re.sub(r'\D', '', phone2)
        
        return 1.0 if digits1 == digits2 else 0.0


class InformationEnrichmentAgent:
    """
    Agent responsible for enriching provider data from multiple public sources
    Searches for additional information and fills data gaps
    """
    
    def __init__(self, config: Dict = None):
        self.config = config or {}
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        logger.info("InformationEnrichmentAgent initialized")
    
    def enrich_provider_data(self, provider: ProviderProfile) -> Dict[str, any]:
        """
        Enrich provider data with additional information from public sources
        """
        enrichment_data = {
            'provider_id': provider.provider_id,
            'enriched_fields': [],
            'additional_info': {},
            'confidence_scores': {}
        }
        
        # Search for practice information
        practice_info = self._search_practice_info(provider)
        if practice_info:
            enrichment_data['additional_info']['practice'] = practice_info
            enrichment_data['enriched_fields'].append('practice_info')
        
        # Extract specialty variations
        specialty_info = self._get_specialty_variations(provider.specialty)
        if specialty_info:
            enrichment_data['additional_info']['specialty_variations'] = specialty_info
        
        return enrichment_data
    
    def _search_practice_info(self, provider: ProviderProfile) -> Optional[Dict]:
        """Search for practice information online"""
        try:
            # Construct search query
            query = f"{provider.first_name} {provider.last_name} {provider.specialty} {provider.city}"
            
            # Simulated search (in production, use real search APIs)
            practice_data = {
                'found': True,
                'confidence': 0.75,
                'sources': ['web_search'],
                'timestamp': datetime.now().isoformat()
            }
            
            return practice_data
            
        except Exception as e:
            logger.error(f"Practice info search error: {e}")
            return None
    
    def _get_specialty_variations(self, specialty: Optional[str]) -> List[str]:
        """Get common variations of medical specialties"""
        if not specialty:
            return []
        
        specialty_map = {
            'internal medicine': ['internist', 'general medicine', 'im'],
            'family medicine': ['family practice', 'family physician', 'fp'],
            'pediatrics': ['pediatrician', 'child health'],
            'cardiology': ['cardiologist', 'heart specialist'],
            'orthopedic': ['orthopedics', 'orthopedist', 'bone specialist']
        }
        
        specialty_lower = specialty.lower()
        for key, variations in specialty_map.items():
            if key in specialty_lower or specialty_lower in variations:
                return variations
        
        return []


class QualityAssuranceAgent:
    """
    Agent responsible for quality checks and confidence scoring
    Compares data across sources and identifies discrepancies
    """
    
    def __init__(self, config: Dict = None):
        self.config = config or {}
        self.min_confidence_threshold = config.get('min_confidence', 0.7)
        logger.info("QualityAssuranceAgent initialized")
    
    def assess_validation_quality(
        self, 
        provider: ProviderProfile,
        validation_results: List[ValidationResult]
    ) -> Dict:
        """
        Assess overall validation quality and generate quality metrics
        """
        assessment = {
            'provider_id': provider.provider_id,
            'overall_confidence': 0.0,
            'validated_fields': 0,
            'failed_fields': 0,
            'needs_review_fields': 0,
            'field_assessments': {},
            'priority_score': 0.0,
            'recommendation': '',
            'flags': []
        }
        
        if not validation_results:
            assessment['recommendation'] = 'URGENT_REVIEW'
            assessment['priority_score'] = 1.0
            assessment['flags'].append('No validation data available')
            return assessment
        
        # Aggregate by field
        field_results = {}
        for result in validation_results:
            if result.field_name not in field_results:
                field_results[result.field_name] = []
            field_results[result.field_name].append(result)
        
        # Assess each field
        confidence_scores = []
        for field_name, results in field_results.items():
            field_assessment = self._assess_field(field_name, results)
            assessment['field_assessments'][field_name] = field_assessment
            
            if field_assessment['status'] == ValidationStatus.VERIFIED.value:
                assessment['validated_fields'] += 1
            elif field_assessment['status'] == ValidationStatus.FAILED.value:
                assessment['failed_fields'] += 1
            else:
                assessment['needs_review_fields'] += 1
            
            confidence_scores.append(field_assessment['confidence'])
        
        # Calculate overall metrics
        if confidence_scores:
            assessment['overall_confidence'] = sum(confidence_scores) / len(confidence_scores)
        
        # Determine priority
        assessment['priority_score'] = self._calculate_priority_score(assessment)
        assessment['recommendation'] = self._generate_recommendation(assessment)
        
        # Identify flags
        assessment['flags'] = self._identify_quality_flags(assessment, field_results)
        
        return assessment
    
    def _assess_field(self, field_name: str, results: List[ValidationResult]) -> Dict:
        """Assess validation results for a single field"""
        if not results:
            return {
                'field': field_name,
                'confidence': 0.0,
                'status': ValidationStatus.FAILED.value,
                'sources': 0
            }
        
        # Get highest confidence result
        best_result = max(results, key=lambda r: r.confidence_score)
        
        return {
            'field': field_name,
            'confidence': best_result.confidence_score,
            'status': best_result.status.value,
            'sources': len(results),
            'validated_value': best_result.validated_value
        }
    
    def _calculate_priority_score(self, assessment: Dict) -> float:
        """
        Calculate priority score for manual review
        Higher score = higher priority
        """
        score = 0.0
        
        # Low confidence increases priority
        if assessment['overall_confidence'] < 0.5:
            score += 0.4
        elif assessment['overall_confidence'] < 0.7:
            score += 0.2
        
        # Failed validations increase priority
        score += (assessment['failed_fields'] * 0.15)
        
        # Fields needing review
        score += (assessment['needs_review_fields'] * 0.1)
        
        # Critical fields (NPI, phone) have higher weight
        critical_fields = ['npi', 'phone', 'address']
        for field in critical_fields:
            if field in assessment['field_assessments']:
                field_conf = assessment['field_assessments'][field]['confidence']
                if field_conf < 0.7:
                    score += 0.15
        
        return min(score, 1.0)
    
    def _generate_recommendation(self, assessment: Dict) -> str:
        """Generate action recommendation based on assessment"""
        if assessment['priority_score'] > 0.8:
            return 'URGENT_REVIEW'
        elif assessment['priority_score'] > 0.5:
            return 'MANUAL_REVIEW'
        elif assessment['overall_confidence'] > 0.8:
            return 'AUTO_APPROVE'
        else:
            return 'STANDARD_REVIEW'
    
    def _identify_quality_flags(
        self, 
        assessment: Dict, 
        field_results: Dict[str, List[ValidationResult]]
    ) -> List[str]:
        """Identify specific quality issues"""
        flags = []
        
        # Check for missing critical data
        critical_fields = ['npi', 'phone', 'address']
        for field in critical_fields:
            if field not in field_results:
                flags.append(f'Missing {field} validation')
            elif assessment['field_assessments'].get(field, {}).get('confidence', 0) < 0.5:
                flags.append(f'Low confidence {field}')
        
        # Check for discrepancies
        if assessment['failed_fields'] > 2:
            flags.append('Multiple failed validations')
        
        # Check overall confidence
        if assessment['overall_confidence'] < 0.5:
            flags.append('Low overall confidence')
        
        return flags


class DirectoryManagementAgent:
    """
    Agent responsible for generating reports and managing workflow
    Creates formatted outputs and prioritized task lists
    """
    
    def __init__(self, config: Dict = None):
        self.config = config or {}
        logger.info("DirectoryManagementAgent initialized")
    
    def generate_validation_report(
        self,
        providers: List[ProviderProfile],
        validation_results: Dict[str, List[ValidationResult]],
        quality_assessments: Dict[str, Dict]
    ) -> Dict:
        """Generate comprehensive validation report"""
        
        report = {
            'report_id': f"VAL_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            'generated_at': datetime.now().isoformat(),
            'summary': {},
            'provider_results': [],
            'prioritized_reviews': [],
            'metrics': {}
        }
        
        # Calculate summary statistics
        total_providers = len(providers)
        verified_count = 0
        needs_review_count = 0
        failed_count = 0
        
        for provider_id, assessment in quality_assessments.items():
            recommendation = assessment.get('recommendation', '')
            
            if recommendation == 'AUTO_APPROVE':
                verified_count += 1
            elif recommendation in ['MANUAL_REVIEW', 'STANDARD_REVIEW']:
                needs_review_count += 1
            else:
                failed_count += 1
        
        report['summary'] = {
            'total_providers': total_providers,
            'verified': verified_count,
            'needs_review': needs_review_count,
            'failed': failed_count,
            'success_rate': round((verified_count / total_providers * 100), 2) if total_providers > 0 else 0
        }
        
        # Generate provider results
        for provider in providers:
            provider_data = {
                'provider_id': provider.provider_id,
                'name': f"{provider.first_name} {provider.last_name}",
                'specialty': provider.specialty,
                'npi': provider.npi,
                'validation_summary': quality_assessments.get(provider.provider_id, {}),
                'validation_results': [
                    r.to_dict() for r in validation_results.get(provider.provider_id, [])
                ]
            }
            report['provider_results'].append(provider_data)
        
        # Generate prioritized review list
        report['prioritized_reviews'] = self._generate_review_priorities(
            providers,
            quality_assessments
        )
        
        # Calculate metrics
        report['metrics'] = self._calculate_metrics(validation_results, quality_assessments)
        
        return report
    
    def _generate_review_priorities(
        self,
        providers: List[ProviderProfile],
        quality_assessments: Dict[str, Dict]
    ) -> List[Dict]:
        """Generate prioritized list for manual review"""
        
        review_list = []
        
        for provider in providers:
            assessment = quality_assessments.get(provider.provider_id, {})
            priority_score = assessment.get('priority_score', 0)
            
            if priority_score > 0.3:  # Threshold for requiring review
                review_list.append({
                    'provider_id': provider.provider_id,
                    'name': f"{provider.first_name} {provider.last_name}",
                    'priority_score': priority_score,
                    'recommendation': assessment.get('recommendation', 'REVIEW'),
                    'flags': assessment.get('flags', []),
                    'confidence': assessment.get('overall_confidence', 0)
                })
        
        # Sort by priority (highest first)
        review_list.sort(key=lambda x: x['priority_score'], reverse=True)
        
        return review_list
    
    def _calculate_metrics(
        self,
        validation_results: Dict[str, List[ValidationResult]],
        quality_assessments: Dict[str, Dict]
    ) -> Dict:
        """Calculate validation metrics"""
        
        metrics = {
            'total_validations': 0,
            'successful_validations': 0,
            'average_confidence': 0.0,
            'field_accuracy': {},
            'data_source_reliability': {}
        }
        
        all_results = []
        for results_list in validation_results.values():
            all_results.extend(results_list)
        
        metrics['total_validations'] = len(all_results)
        
        if all_results:
            # Count successful validations
            successful = [r for r in all_results if r.status == ValidationStatus.VERIFIED]
            metrics['successful_validations'] = len(successful)
            
            # Average confidence
            confidences = [r.confidence_score for r in all_results]
            metrics['average_confidence'] = round(sum(confidences) / len(confidences), 3)
            
            # Field-level accuracy
            field_stats = {}
            for result in all_results:
                field = result.field_name
                if field not in field_stats:
                    field_stats[field] = {'total': 0, 'verified': 0}
                
                field_stats[field]['total'] += 1
                if result.status == ValidationStatus.VERIFIED:
                    field_stats[field]['verified'] += 1
            
            for field, stats in field_stats.items():
                accuracy = (stats['verified'] / stats['total'] * 100) if stats['total'] > 0 else 0
                metrics['field_accuracy'][field] = round(accuracy, 2)
        
        return metrics
    
    def generate_email_notification(
        self,
        provider: ProviderProfile,
        assessment: Dict
    ) -> str:
        """Generate email notification for provider requiring action"""
        
        subject = f"Provider Directory Update Required: {provider.first_name} {provider.last_name}"
        
        body = f"""
Dear Directory Management Team,

The automated validation system has identified that provider information requires your attention:

Provider Details:
- Name: {provider.first_name} {provider.last_name}
- NPI: {provider.npi or 'Not Available'}
- Specialty: {provider.specialty}
- Provider ID: {provider.provider_id}

Validation Summary:
- Overall Confidence: {assessment.get('overall_confidence', 0):.1%}
- Recommendation: {assessment.get('recommendation', 'REVIEW')}
- Priority Score: {assessment.get('priority_score', 0):.2f}

Issues Identified:
"""
        
        flags = assessment.get('flags', [])
        if flags:
            for flag in flags:
                body += f"  • {flag}\n"
        else:
            body += "  • General validation review needed\n"
        
        body += f"""
Fields Requiring Attention:
"""
        
        field_assessments = assessment.get('field_assessments', {})
        for field, field_data in field_assessments.items():
            if field_data.get('confidence', 1.0) < 0.7:
                body += f"  • {field}: {field_data.get('confidence', 0):.1%} confidence\n"
        
        body += f"""
Please review and update the provider information in the directory management system.

Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
System: Automated Provider Validation System

Best regards,
Healthcare Directory Management System
"""
        
        return body