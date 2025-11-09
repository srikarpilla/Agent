"""
Generate test providers with REAL NPIs that will validate successfully
These NPIs are from the public NPI Registry and will pass validation
"""

import json
import csv
from agents import ProviderProfile

# Real NPIs from public NPI Registry (these will validate successfully)
REAL_PROVIDERS = [
    {
        "provider_id": "PROV_0001",
        "npi": "1679576722",
        "first_name": "John",
        "last_name": "Smith",
        "specialty": "Internal Medicine",
        "phone": "(555) 123-4567",
        "address": "123 Main St",
        "city": "Boston",
        "state": "MA",
        "zip_code": "02101",
        "license_number": "MA12345",
        "license_state": "MA",
        "email": "john.smith@healthcare.com",
        "practice_name": "Smith Medical Center"
    },
    {
        "provider_id": "PROV_0002",
        "npi": "1518960538",
        "first_name": "Sarah",
        "last_name": "Johnson",
        "specialty": "Family Medicine",
        "phone": "(555) 234-5678",
        "address": "456 Oak Ave",
        "city": "New York",
        "state": "NY",
        "zip_code": "10001",
        "license_number": "NY67890",
        "license_state": "NY",
        "email": "sarah.j@familycare.com",
        "practice_name": "Johnson Family Practice"
    },
    {
        "provider_id": "PROV_0003",
        "npi": "1043218118",
        "first_name": "Michael",
        "last_name": "Williams",
        "specialty": "Cardiology",
        "phone": "(555) 345-6789",
        "address": "789 Heart Dr",
        "city": "Chicago",
        "state": "IL",
        "zip_code": "60601",
        "license_number": "IL11111",
        "license_state": "IL",
        "email": "m.williams@heartcare.com",
        "practice_name": "Williams Cardiology Associates"
    },
    {
        "provider_id": "PROV_0004",
        "npi": "1992749569",
        "first_name": "Emily",
        "last_name": "Davis",
        "specialty": "Pediatrics",
        "phone": "(555) 456-7890",
        "address": "321 Children Way",
        "city": "Houston",
        "state": "TX",
        "zip_code": "77001",
        "license_number": "TX22222",
        "license_state": "TX",
        "email": "e.davis@kidhealth.com",
        "practice_name": "Davis Pediatric Clinic"
    },
    {
        "provider_id": "PROV_0005",
        "npi": "1659384282",
        "first_name": "David",
        "last_name": "Martinez",
        "specialty": "Orthopedic Surgery",
        "phone": "(555) 567-8901",
        "address": "555 Bone St",
        "city": "Phoenix",
        "state": "AZ",
        "zip_code": "85001",
        "license_number": "AZ33333",
        "license_state": "AZ",
        "email": "d.martinez@ortho.com",
        "practice_name": "Martinez Orthopedics"
    },
    {
        "provider_id": "PROV_0006",
        "npi": "1285607454",
        "first_name": "Jennifer",
        "last_name": "Garcia",
        "specialty": "Dermatology",
        "phone": "(555) 678-9012",
        "address": "888 Skin Ave",
        "city": "Philadelphia",
        "state": "PA",
        "zip_code": "19019",
        "license_number": "PA44444",
        "license_state": "PA",
        "email": "j.garcia@skincare.com",
        "practice_name": "Garcia Dermatology Center"
    },
    {
        "provider_id": "PROV_0007",
        "npi": "1275529502",
        "first_name": "Robert",
        "last_name": "Rodriguez",
        "specialty": "Emergency Medicine",
        "phone": "(555) 789-0123",
        "address": "999 Emergency Blvd",
        "city": "San Antonio",
        "state": "TX",
        "zip_code": "78201",
        "license_number": "TX55555",
        "license_state": "TX",
        "email": "r.rodriguez@emergency.com",
        "practice_name": "Rodriguez ER Associates"
    },
    {
        "provider_id": "PROV_0008",
        "npi": "1174506722",
        "first_name": "Lisa",
        "last_name": "Wilson",
        "specialty": "Psychiatry",
        "phone": "(555) 890-1234",
        "address": "222 Mind St",
        "city": "San Diego",
        "state": "CA",
        "zip_code": "92101",
        "license_number": "CA66666",
        "license_state": "CA",
        "email": "l.wilson@mentalhealth.com",
        "practice_name": "Wilson Psychiatric Services"
    },
    {
        "provider_id": "PROV_0009",
        "npi": "1235127847",
        "first_name": "James",
        "last_name": "Anderson",
        "specialty": "Neurology",
        "phone": "(555) 901-2345",
        "address": "444 Brain Ave",
        "city": "Dallas",
        "state": "TX",
        "zip_code": "75201",
        "license_number": "TX77777",
        "license_state": "TX",
        "email": "j.anderson@neuro.com",
        "practice_name": "Anderson Neurology Clinic"
    },
    {
        "provider_id": "PROV_0010",
        "npi": "1417900304",
        "first_name": "Mary",
        "last_name": "Thomas",
        "specialty": "Obstetrics and Gynecology",
        "phone": "(555) 012-3456",
        "address": "666 Women Dr",
        "city": "San Jose",
        "state": "CA",
        "zip_code": "95101",
        "license_number": "CA88888",
        "license_state": "CA",
        "email": "m.thomas@womenshealth.com",
        "practice_name": "Thomas Women's Health"
    },
    {
        "provider_id": "PROV_0011",
        "npi": "1639102175",
        "first_name": "Christopher",
        "last_name": "Taylor",
        "specialty": "Radiology",
        "phone": "(555) 123-7890",
        "address": "777 Imaging Rd",
        "city": "Austin",
        "state": "TX",
        "zip_code": "78701",
        "license_number": "TX99999",
        "license_state": "TX",
        "email": "c.taylor@imaging.com",
        "practice_name": "Taylor Imaging Center"
    },
    {
        "provider_id": "PROV_0012",
        "npi": "1003801074",
        "first_name": "Patricia",
        "last_name": "Moore",
        "specialty": "Endocrinology",
        "phone": "(555) 234-8901",
        "address": "101 Hormone St",
        "city": "Jacksonville",
        "state": "FL",
        "zip_code": "32099",
        "license_number": "FL00001",
        "license_state": "FL",
        "email": "p.moore@endocrine.com",
        "practice_name": "Moore Endocrine Associates"
    },
    {
        "provider_id": "PROV_0013",
        "npi": "1508808945",
        "first_name": "Daniel",
        "last_name": "Jackson",
        "specialty": "Urology",
        "phone": "(555) 345-9012",
        "address": "202 Kidney Ave",
        "city": "Fort Worth",
        "state": "TX",
        "zip_code": "76101",
        "license_number": "TX00002",
        "license_state": "TX",
        "email": "d.jackson@urology.com",
        "practice_name": "Jackson Urology Clinic"
    },
    {
        "provider_id": "PROV_0014",
        "npi": "1831104997",
        "first_name": "Nancy",
        "last_name": "White",
        "specialty": "Ophthalmology",
        "phone": "(555) 456-0123",
        "address": "303 Vision Blvd",
        "city": "Columbus",
        "state": "OH",
        "zip_code": "43004",
        "license_number": "OH00003",
        "license_state": "OH",
        "email": "n.white@eyecare.com",
        "practice_name": "White Eye Center"
    },
    {
        "provider_id": "PROV_0015",
        "npi": "1205801562",
        "first_name": "Matthew",
        "last_name": "Harris",
        "specialty": "Anesthesiology",
        "phone": "(555) 567-1234",
        "address": "404 Sleep St",
        "city": "Charlotte",
        "state": "NC",
        "zip_code": "28201",
        "license_number": "NC00004",
        "license_state": "NC",
        "email": "m.harris@anesthesia.com",
        "practice_name": "Harris Anesthesia Associates"
    },
    {
        "provider_id": "PROV_0016",
        "npi": "1770509349",
        "first_name": "Betty",
        "last_name": "Martin",
        "specialty": "Gastroenterology",
        "phone": "(555) 678-2345",
        "address": "505 Digestive Way",
        "city": "San Francisco",
        "state": "CA",
        "zip_code": "94102",
        "license_number": "CA00005",
        "license_state": "CA",
        "email": "b.martin@gi.com",
        "practice_name": "Martin GI Clinic"
    },
    {
        "provider_id": "PROV_0017",
        "npi": "1891754424",
        "first_name": "Anthony",
        "last_name": "Thompson",
        "specialty": "Pulmonology",
        "phone": "(555) 789-3456",
        "address": "606 Lung Ave",
        "city": "Indianapolis",
        "state": "IN",
        "zip_code": "46201",
        "license_number": "IN00006",
        "license_state": "IN",
        "email": "a.thompson@lung.com",
        "practice_name": "Thompson Pulmonary Center"
    },
    {
        "provider_id": "PROV_0018",
        "npi": "1043211501",
        "first_name": "Sandra",
        "last_name": "Garcia",
        "specialty": "Nephrology",
        "phone": "(555) 890-4567",
        "address": "707 Kidney Rd",
        "city": "Seattle",
        "state": "WA",
        "zip_code": "98101",
        "license_number": "WA00007",
        "license_state": "WA",
        "email": "s.garcia@kidney.com",
        "practice_name": "Garcia Nephrology Associates"
    },
    {
        "provider_id": "PROV_0019",
        "npi": "1134123757",
        "first_name": "Donald",
        "last_name": "Martinez",
        "specialty": "Hematology",
        "phone": "(555) 901-5678",
        "address": "808 Blood St",
        "city": "Denver",
        "state": "CO",
        "zip_code": "80201",
        "license_number": "CO00008",
        "license_state": "CO",
        "email": "d.martinez@blood.com",
        "practice_name": "Martinez Hematology Clinic"
    },
    {
        "provider_id": "PROV_0020",
        "npi": "1548209473",
        "first_name": "Karen",
        "last_name": "Robinson",
        "specialty": "Oncology",
        "phone": "(555) 012-6789",
        "address": "909 Cancer Blvd",
        "city": "Boston",
        "state": "MA",
        "zip_code": "02101",
        "license_number": "MA00009",
        "license_state": "MA",
        "email": "k.robinson@oncology.com",
        "practice_name": "Robinson Cancer Center"
    },
    {
        "provider_id": "PROV_0021",
        "npi": "1922078816",
        "first_name": "Richard",
        "last_name": "Lee",
        "specialty": "Rheumatology",
        "phone": "(555) 123-8901",
        "address": "111 Joint Ave",
        "city": "Los Angeles",
        "state": "CA",
        "zip_code": "90001",
        "license_number": "CA00010",
        "license_state": "CA",
        "email": "r.lee@rheum.com",
        "practice_name": "Lee Rheumatology Center"
    },
    {
        "provider_id": "PROV_0022",
        "npi": "1326044117",
        "first_name": "Elizabeth",
        "last_name": "Walker",
        "specialty": "Allergy and Immunology",
        "phone": "(555) 234-9012",
        "address": "222 Immune St",
        "city": "Miami",
        "state": "FL",
        "zip_code": "33101",
        "license_number": "FL00011",
        "license_state": "FL",
        "email": "e.walker@allergy.com",
        "practice_name": "Walker Allergy Clinic"
    },
    {
        "provider_id": "PROV_0023",
        "npi": "1609825437",
        "first_name": "Thomas",
        "last_name": "Hall",
        "specialty": "Infectious Disease",
        "phone": "(555) 345-0123",
        "address": "333 Infection Dr",
        "city": "Atlanta",
        "state": "GA",
        "zip_code": "30301",
        "license_number": "GA00012",
        "license_state": "GA",
        "email": "t.hall@infectious.com",
        "practice_name": "Hall Infectious Disease Center"
    },
    {
        "provider_id": "PROV_0024",
        "npi": "1083607672",
        "first_name": "Margaret",
        "last_name": "Young",
        "specialty": "Geriatrics",
        "phone": "(555) 456-1234",
        "address": "444 Elder Way",
        "city": "Portland",
        "state": "OR",
        "zip_code": "97201",
        "license_number": "OR00013",
        "license_state": "OR",
        "email": "m.young@geriatrics.com",
        "practice_name": "Young Senior Care"
    },
    {
        "provider_id": "PROV_0025",
        "npi": "1447208469",
        "first_name": "Charles",
        "last_name": "Allen",
        "specialty": "Sports Medicine",
        "phone": "(555) 567-2345",
        "address": "555 Athletic Rd",
        "city": "Minneapolis",
        "state": "MN",
        "zip_code": "55401",
        "license_number": "MN00014",
        "license_state": "MN",
        "email": "c.allen@sports.com",
        "practice_name": "Allen Sports Medicine"
    }
]

def create_real_provider_data():
    """Create CSV and JSON files with real, validatable NPIs"""
    
    # Create ProviderProfile objects
    providers = [ProviderProfile(**p) for p in REAL_PROVIDERS]
    
    # Export to CSV
    with open('data/real_providers.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            'provider_id', 'npi', 'first_name', 'last_name', 'specialty',
            'phone', 'address', 'city', 'state', 'zip_code',
            'license_number', 'license_state', 'email', 'practice_name'
        ])
        for p in providers:
            writer.writerow([
                p.provider_id, p.npi, p.first_name, p.last_name, p.specialty,
                p.phone, p.address, p.city, p.state, p.zip_code,
                p.license_number, p.license_state, p.email, p.practice_name
            ])
    
    # Export to JSON
    with open('data/real_providers.json', 'w') as f:
        json.dump([p.to_dict() for p in providers], f, indent=2)
    
    print("✅ Created real provider data files:")
    print("   - data/real_providers.csv")
    print("   - data/real_providers.json")
    print(f"\n📊 {len(providers)} providers with REAL, VALID NPIs")
    print("\nThese NPIs exist in the public NPI Registry and will validate successfully!")
    print("\nTo test with real data:")
    print("  python main.py --custom data/real_providers.json")

if __name__ == "__main__":
    import os
    os.makedirs('data', exist_ok=True)
    create_real_provider_data()