"""
Synthetic Provider Data Generator
Creates realistic provider datasets with intentional data quality issues
"""

import random
import string
from typing import List, Dict
from dataclasses import dataclass

from agents import ProviderProfile


class SyntheticDataGenerator:
    """Generate realistic provider data with controlled quality issues"""
    
    FIRST_NAMES = [
        "James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda",
        "William", "Elizabeth", "David", "Barbara", "Richard", "Susan", "Joseph", "Jessica",
        "Thomas", "Sarah", "Charles", "Karen", "Christopher", "Nancy", "Daniel", "Lisa",
        "Matthew", "Betty", "Anthony", "Margaret", "Mark", "Sandra", "Donald", "Ashley"
    ]
    
    LAST_NAMES = [
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
        "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas",
        "Taylor", "Moore", "Jackson", "Martin", "Lee", "Thompson", "White", "Harris",
        "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Walker", "Young", "Allen"
    ]
    
    SPECIALTIES = [
        "Internal Medicine", "Family Medicine", "Pediatrics", "Cardiology",
        "Orthopedic Surgery", "Dermatology", "Psychiatry", "Neurology",
        "Emergency Medicine", "Radiology", "Anesthesiology", "Obstetrics and Gynecology",
        "General Surgery", "Ophthalmology", "Urology", "Gastroenterology",
        "Endocrinology", "Pulmonology", "Nephrology", "Hematology"
    ]
    
    CITIES = [
        ("New York", "NY", "10001"), ("Los Angeles", "CA", "90001"),
        ("Chicago", "IL", "60601"), ("Houston", "TX", "77001"),
        ("Phoenix", "AZ", "85001"), ("Philadelphia", "PA", "19019"),
        ("San Antonio", "TX", "78201"), ("San Diego", "CA", "92101"),
        ("Dallas", "TX", "75201"), ("San Jose", "CA", "95101"),
        ("Austin", "TX", "78701"), ("Jacksonville", "FL", "32099"),
        ("Fort Worth", "TX", "76101"), ("Columbus", "OH", "43004"),
        ("Charlotte", "NC", "28201"), ("San Francisco", "CA", "94102"),
        ("Indianapolis", "IN", "46201"), ("Seattle", "WA", "98101"),
        ("Denver", "CO", "80201"), ("Boston", "MA", "02101")
    ]
    
    STREET_NAMES = [
        "Main", "Oak", "Pine", "Maple", "Cedar", "Elm", "Washington",
        "Lake", "Hill", "Park", "Market", "Church", "Spring", "Center",
        "Medical Center", "Healthcare", "Hospital", "Clinic"
    ]
    
    STREET_TYPES = ["St", "Ave", "Blvd", "Dr", "Rd", "Ln", "Way", "Ct"]
    
    PRACTICE_NAMES = [
        "Medical Center", "Health Clinic", "Family Practice", "Medical Associates",
        "Healthcare Partners", "Wellness Center", "Medical Group", "Primary Care",
        "Specialty Clinic", "Health Services", "Medical Plaza", "Care Center"
    ]
    
    def __init__(self, error_rate: float = 0.3):
        """
        Initialize generator
        error_rate: Percentage of providers with intentional data quality issues (0.0-1.0)
        """
        self.error_rate = error_rate
        random.seed(42)  # For reproducibility
    
    def generate_providers(self, count: int) -> List[ProviderProfile]:
        """Generate specified number of provider profiles"""
        providers = []
        
        for i in range(count):
            provider = self._generate_single_provider(f"PROV_{i+1:04d}")
            
            # Introduce data quality issues
            if random.random() < self.error_rate:
                provider = self._introduce_data_issues(provider)
            
            providers.append(provider)
        
        return providers
    
    def _generate_single_provider(self, provider_id: str) -> ProviderProfile:
        """Generate a single provider with clean data"""
        first_name = random.choice(self.FIRST_NAMES)
        last_name = random.choice(self.LAST_NAMES)
        specialty = random.choice(self.SPECIALTIES)
        
        # Generate NPI (10 random digits)
        npi = ''.join([str(random.randint(0, 9)) for _ in range(10)])
        
        # Generate address
        city, state, base_zip = random.choice(self.CITIES)
        street_num = random.randint(100, 9999)
        street_name = random.choice(self.STREET_NAMES)
        street_type = random.choice(self.STREET_TYPES)
        address = f"{street_num} {street_name} {street_type}"
        
        # Vary ZIP slightly
        zip_code = str(int(base_zip) + random.randint(0, 99))
        
        # Generate phone
        area_code = random.choice(['212', '213', '312', '713', '602', '215', '210', '619', '214', '408'])
        phone = f"({area_code}) {random.randint(200, 999)}-{random.randint(1000, 9999)}"
        
        # Generate email
        email = f"{first_name.lower()}.{last_name.lower()}@{self._generate_domain()}"
        
        # Generate license
        license_num = f"{state}{random.randint(10000, 99999)}"
        
        # Generate practice name
        practice_name = f"{last_name} {random.choice(self.PRACTICE_NAMES)}"
        
        return ProviderProfile(
            provider_id=provider_id,
            npi=npi,
            first_name=first_name,
            last_name=last_name,
            specialty=specialty,
            phone=phone,
            address=address,
            city=city,
            state=state,
            zip_code=zip_code,
            license_number=license_num,
            license_state=state,
            email=email,
            practice_name=practice_name
        )
    
    def _introduce_data_issues(self, provider: ProviderProfile) -> ProviderProfile:
        """Introduce realistic data quality issues"""
        issue_types = [
            'outdated_phone',
            'wrong_address',
            'missing_npi',
            'incorrect_specialty',
            'invalid_email',
            'wrong_zip',
            'transposed_digits'
        ]
        
        # Randomly select 1-3 issues
        num_issues = random.randint(1, 3)
        issues = random.sample(issue_types, num_issues)
        
        for issue in issues:
            if issue == 'outdated_phone':
                # Wrong phone number
                provider.phone = f"({random.randint(200, 999)}) {random.randint(200, 999)}-{random.randint(1000, 9999)}"
            
            elif issue == 'wrong_address':
                # Outdated address
                provider.address = f"{random.randint(100, 9999)} Old {random.choice(self.STREET_NAMES)} St"
            
            elif issue == 'missing_npi':
                # Missing or invalid NPI
                if random.random() < 0.5:
                    provider.npi = None
                else:
                    provider.npi = ''.join([str(random.randint(0, 9)) for _ in range(9)])  # Wrong length
            
            elif issue == 'incorrect_specialty':
                # Slightly wrong specialty name
                if provider.specialty:
                    provider.specialty = provider.specialty.replace('Medicine', 'Med')
            
            elif issue == 'invalid_email':
                # Malformed email
                provider.email = provider.email.replace('@', '(at)') if provider.email else None
            
            elif issue == 'wrong_zip':
                # Wrong ZIP code
                provider.zip_code = str(random.randint(10000, 99999))
            
            elif issue == 'transposed_digits':
                # Transpose digits in phone
                if provider.phone:
                    digits = [c for c in provider.phone if c.isdigit()]
                    if len(digits) >= 10:
                        # Swap two random digits
                        i, j = random.sample(range(len(digits)), 2)
                        digits[i], digits[j] = digits[j], digits[i]
                        provider.phone = ''.join(digits)
        
        return provider
    
    def _generate_domain(self) -> str:
        """Generate a realistic medical practice domain"""
        domains = [
            "healthpartners.com", "medicalgroup.org", "healthcare.com",
            "familymed.net", "primarycare.org", "clinic.com",
            "medcenter.org", "hospital.com", "wellness.net"
        ]
        return random.choice(domains)
    
    def generate_with_statistics(self, count: int) -> Dict:
        """
        Generate providers and return with statistics
        """
        providers = self.generate_providers(count)
        
        # Calculate statistics
        issues_count = 0
        issue_types = {
            'missing_data': 0,
            'incorrect_data': 0,
            'invalid_format': 0
        }
        
        for provider in providers:
            has_issue = False
            
            if not provider.npi or len(provider.npi or '') != 10:
                issues_count += 1
                issue_types['missing_data'] += 1
                has_issue = True
            
            if provider.phone and '(' not in provider.phone:
                issues_count += 1
                issue_types['invalid_format'] += 1
                has_issue = True
            
            if provider.email and '@' not in provider.email:
                issues_count += 1
                issue_types['invalid_format'] += 1
                has_issue = True
        
        return {
            'providers': providers,
            'statistics': {
                'total_generated': count,
                'providers_with_issues': issues_count,
                'issue_rate': round(issues_count / count, 2) if count > 0 else 0,
                'issue_breakdown': issue_types
            }
        }


class ScenarioGenerator:
    """Generate specific validation scenarios for testing"""
    
    def __init__(self):
        self.data_gen = SyntheticDataGenerator()
    
    def scenario_daily_contact_validation(self) -> List[ProviderProfile]:
        """
        Scenario: Daily batch of 200 providers for contact validation
        40% have outdated contact information
        """
        return self.data_gen.generate_providers(200)
    
    def scenario_new_provider_onboarding(self) -> List[ProviderProfile]:
        """
        Scenario: 25 new providers applying for network inclusion
        Need comprehensive credential verification
        """
        providers = self.data_gen.generate_providers(25)
        
        # Ensure all have complete initial data
        for provider in providers:
            if not provider.npi:
                provider.npi = ''.join([str(random.randint(0, 9)) for _ in range(10)])
            if not provider.license_number:
                provider.license_number = f"{provider.state}{random.randint(10000, 99999)}"
        
        return providers
    
    def scenario_directory_quality_assessment(self) -> List[ProviderProfile]:
        """
        Scenario: Weekly assessment of 500 providers
        Various data quality issues to identify and prioritize
        """
        return self.data_gen.generate_providers(500)
    
    def scenario_high_priority_updates(self) -> List[ProviderProfile]:
        """
        Scenario: 50 providers with critical data issues
        All need urgent attention
        """
        generator = SyntheticDataGenerator(error_rate=0.9)  # 90% have issues
        return generator.generate_providers(50)


def create_sample_csv(providers: List[ProviderProfile], filename: str) -> None:
    """Export providers to CSV file"""
    import csv
    
    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        
        # Header
        writer.writerow([
            'provider_id', 'npi', 'first_name', 'last_name', 'specialty',
            'phone', 'address', 'city', 'state', 'zip_code',
            'license_number', 'license_state', 'email', 'practice_name'
        ])
        
        # Data
        for p in providers:
            writer.writerow([
                p.provider_id, p.npi, p.first_name, p.last_name, p.specialty,
                p.phone, p.address, p.city, p.state, p.zip_code,
                p.license_number, p.license_state, p.email, p.practice_name
            ])
    
    print(f"Exported {len(providers)} providers to {filename}")


def create_sample_json(providers: List[ProviderProfile], filename: str) -> None:
    """Export providers to JSON file"""
    import json
    
    data = [p.to_dict() for p in providers]
    
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2)
    
    print(f"Exported {len(providers)} providers to {filename}")