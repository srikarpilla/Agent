"""
Provider PDF Extraction Module using Vision-Language Models
Handles scanned PDFs and unstructured documents
"""

import os
import re
import json
import logging
from typing import Dict, List, Optional
from dataclasses import dataclass
import base64
from io import BytesIO

try:
    from pdf2image import convert_from_path, convert_from_bytes
    import pytesseract
    from PIL import Image
except ImportError:
    logging.warning("PDF processing libraries not installed. Install: pdf2image, pytesseract, pillow")

try:
    import openai
except ImportError:
    logging.warning("OpenAI library not installed. VLM features will be limited")


logger = logging.getLogger(__name__)


@dataclass
class ExtractedProviderData:
    """Structure for extracted provider data from PDFs"""
    confidence_score: float
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    npi: Optional[str] = None
    specialty: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    license_number: Optional[str] = None
    license_state: Optional[str] = None
    email: Optional[str] = None
    practice_name: Optional[str] = None
    raw_text: str = ""
    extraction_method: str = "unknown"


class PDFExtractor:
    """
    Advanced PDF extraction using multiple methods:
    1. VLM-based extraction (GPT-4 Vision)
    2. OCR fallback (Tesseract)
    3. Rule-based pattern matching
    """
    
    def __init__(self, openai_api_key: Optional[str] = None):
        self.openai_api_key = openai_api_key or os.getenv('OPENAI_API_KEY')
        if self.openai_api_key:
            openai.api_key = self.openai_api_key
        
        logger.info("PDFExtractor initialized")
    
    def extract_from_pdf(self, pdf_path: str) -> ExtractedProviderData:
        """
        Extract provider data from PDF using best available method
        """
        try:
            # Convert PDF to images
            images = convert_from_path(pdf_path, dpi=300, first_page=1, last_page=3)
            
            if not images:
                logger.error(f"Could not convert PDF to images: {pdf_path}")
                return self._create_empty_result()
            
            # Try VLM extraction first (most accurate)
            if self.openai_api_key:
                try:
                    result = self._extract_with_vlm(images[0])
                    if result.confidence_score > 0.7:
                        return result
                except Exception as e:
                    logger.warning(f"VLM extraction failed, falling back to OCR: {e}")
            
            # Fallback to OCR
            result = self._extract_with_ocr(images)
            return result
            
        except Exception as e:
            logger.error(f"PDF extraction error: {e}")
            return self._create_empty_result()
    
    def extract_from_bytes(self, pdf_bytes: bytes) -> ExtractedProviderData:
        """Extract provider data from PDF bytes"""
        try:
            images = convert_from_bytes(pdf_bytes, dpi=300, first_page=1, last_page=3)
            
            if not images:
                return self._create_empty_result()
            
            if self.openai_api_key:
                try:
                    result = self._extract_with_vlm(images[0])
                    if result.confidence_score > 0.7:
                        return result
                except Exception as e:
                    logger.warning(f"VLM extraction failed: {e}")
            
            return self._extract_with_ocr(images)
            
        except Exception as e:
            logger.error(f"PDF extraction error: {e}")
            return self._create_empty_result()
    
    def _extract_with_vlm(self, image: Image.Image) -> ExtractedProviderData:
        """
        Extract data using Vision-Language Model (GPT-4 Vision)
        Most accurate method for complex documents
        """
        # Convert image to base64
        buffered = BytesIO()
        image.save(buffered, format="PNG")
        img_base64 = base64.b64encode(buffered.getvalue()).decode()
        
        # Create prompt for extraction
        prompt = """
        Extract the following provider information from this document:
        - First Name
        - Last Name
        - NPI (National Provider Identifier - 10 digits)
        - Specialty/Area of practice
        - Phone number
        - Address (street, city, state, zip)
        - License Number
        - License State
        - Email address
        - Practice Name
        
        Return the data in JSON format with these exact keys:
        {
            "first_name": "",
            "last_name": "",
            "npi": "",
            "specialty": "",
            "phone": "",
            "address": "",
            "city": "",
            "state": "",
            "zip_code": "",
            "license_number": "",
            "license_state": "",
            "email": "",
            "practice_name": "",
            "confidence": 0.0
        }
        
        Set confidence between 0.0 and 1.0 based on how clearly you can read the information.
        If a field is not found, leave it as empty string.
        """
        
        try:
            response = openai.ChatCompletion.create(
                model="gpt-4-vision-preview",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{img_base64}"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=1000
            )
            
            # Parse response
            content = response.choices[0].message.content
            
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                
                return ExtractedProviderData(
                    confidence_score=float(data.get('confidence', 0.8)),
                    first_name=data.get('first_name'),
                    last_name=data.get('last_name'),
                    npi=data.get('npi'),
                    specialty=data.get('specialty'),
                    phone=data.get('phone'),
                    address=data.get('address'),
                    city=data.get('city'),
                    state=data.get('state'),
                    zip_code=data.get('zip_code'),
                    license_number=data.get('license_number'),
                    license_state=data.get('license_state'),
                    email=data.get('email'),
                    practice_name=data.get('practice_name'),
                    raw_text=content,
                    extraction_method="vlm_gpt4"
                )
            
            logger.warning("Could not parse VLM response as JSON")
            return self._create_empty_result()
            
        except Exception as e:
            logger.error(f"VLM extraction error: {e}")
            raise
    
    def _extract_with_ocr(self, images: List[Image.Image]) -> ExtractedProviderData:
        """
        Extract data using OCR (Tesseract)
        Fallback method with pattern matching
        """
        # Combine text from all pages
        full_text = ""
        for image in images[:3]:  # Process first 3 pages
            text = pytesseract.image_to_string(image)
            full_text += text + "\n"
        
        if not full_text.strip():
            logger.warning("No text extracted from OCR")
            return self._create_empty_result()
        
        # Extract fields using pattern matching
        extracted = self._parse_with_patterns(full_text)
        extracted.raw_text = full_text
        extracted.extraction_method = "ocr_tesseract"
        
        # Calculate confidence based on fields found
        fields_found = sum([
            1 for field in [
                extracted.first_name, extracted.last_name, extracted.npi,
                extracted.phone, extracted.address
            ] if field
        ])
        extracted.confidence_score = min(fields_found / 5.0, 0.85)
        
        return extracted
    
    def _parse_with_patterns(self, text: str) -> ExtractedProviderData:
        """
        Parse text using regex patterns for common provider data formats
        """
        result = ExtractedProviderData(confidence_score=0.0)
        
        # NPI pattern (10 digits)
        npi_match = re.search(r'\b(\d{10})\b', text)
        if npi_match:
            result.npi = npi_match.group(1)
        
        # Phone pattern
        phone_patterns = [
            r'\b(\d{3}[-.\s]?\d{3}[-.\s]?\d{4})\b',
            r'\((\d{3})\)\s*(\d{3})[-.\s]?(\d{4})',
        ]
        for pattern in phone_patterns:
            phone_match = re.search(pattern, text)
            if phone_match:
                result.phone = phone_match.group(0)
                break
        
        # Email pattern
        email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
        if email_match:
            result.email = email_match.group(0)
        
        # License number (varies by state, look for common patterns)
        license_patterns = [
            r'License[:\s]+([A-Z0-9-]+)',
            r'Lic[:\s#]+([A-Z0-9-]+)',
            r'MD[:\s]+([A-Z0-9-]+)'
        ]
        for pattern in license_patterns:
            license_match = re.search(pattern, text, re.IGNORECASE)
            if license_match:
                result.license_number = license_match.group(1)
                break
        
        # State abbreviation (2 capital letters)
        state_match = re.search(r'\b([A-Z]{2})\b\s+\d{5}', text)
        if state_match:
            result.state = state_match.group(1)
        
        # ZIP code
        zip_match = re.search(r'\b(\d{5}(?:-\d{4})?)\b', text)
        if zip_match:
            result.zip_code = zip_match.group(1)
        
        # Name extraction (look for "Dr." or "MD" patterns)
        name_patterns = [
            r'Dr[.\s]+([A-Z][a-z]+)\s+([A-Z][a-z]+)',
            r'([A-Z][a-z]+)\s+([A-Z][a-z]+)[,\s]+M\.?D\.?',
            r'Name[:\s]+([A-Z][a-z]+)\s+([A-Z][a-z]+)'
        ]
        for pattern in name_patterns:
            name_match = re.search(pattern, text)
            if name_match:
                result.first_name = name_match.group(1)
                result.last_name = name_match.group(2)
                break
        
        # Specialty extraction (look for common specialties)
        specialties = [
            'internal medicine', 'family medicine', 'pediatrics', 'cardiology',
            'orthopedics', 'dermatology', 'neurology', 'psychiatry', 'surgery',
            'emergency medicine', 'radiology', 'anesthesiology', 'pathology'
        ]
        text_lower = text.lower()
        for specialty in specialties:
            if specialty in text_lower:
                result.specialty = specialty.title()
                break
        
        # Address extraction (basic pattern)
        address_match = re.search(
            r'(\d+\s+[A-Za-z0-9\s,]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Boulevard|Blvd)[.,\s]+[A-Za-z\s]+,\s*[A-Z]{2}\s+\d{5})',
            text,
            re.IGNORECASE
        )
        if address_match:
            full_address = address_match.group(1)
            result.address = full_address
            
            # Try to parse city from address
            city_match = re.search(r',\s*([A-Za-z\s]+),\s*[A-Z]{2}', full_address)
            if city_match:
                result.city = city_match.group(1).strip()
        
        return result
    
    def _create_empty_result(self) -> ExtractedProviderData:
        """Create empty result with zero confidence"""
        return ExtractedProviderData(
            confidence_score=0.0,
            extraction_method="failed"
        )
    
    def validate_extracted_data(self, data: ExtractedProviderData) -> Dict[str, bool]:
        """
        Validate extracted data for correctness
        Returns dict of field: is_valid
        """
        validation = {}
        
        # Validate NPI (must be 10 digits)
        if data.npi:
            validation['npi'] = bool(re.match(r'^\d{10}$', data.npi))
        
        # Validate phone
        if data.phone:
            digits = re.sub(r'\D', '', data.phone)
            validation['phone'] = len(digits) == 10
        
        # Validate email
        if data.email:
            validation['email'] = bool(
                re.match(r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}$', data.email)
            )
        
        # Validate state (must be 2 letters)
        if data.state:
            validation['state'] = bool(re.match(r'^[A-Z]{2}$', data.state))
        
        # Validate ZIP
        if data.zip_code:
            validation['zip_code'] = bool(re.match(r'^\d{5}(-\d{4})?$', data.zip_code))
        
        return validation


class BatchPDFProcessor:
    """
    Process multiple PDFs in batch with progress tracking
    """
    
    def __init__(self, extractor: PDFExtractor):
        self.extractor = extractor
        self.results = []
    
    def process_directory(self, directory_path: str) -> List[ExtractedProviderData]:
        """Process all PDFs in a directory"""
        pdf_files = [f for f in os.listdir(directory_path) if f.endswith('.pdf')]
        
        logger.info(f"Processing {len(pdf_files)} PDF files from {directory_path}")
        
        results = []
        for i, pdf_file in enumerate(pdf_files, 1):
            logger.info(f"Processing {i}/{len(pdf_files)}: {pdf_file}")
            
            try:
                pdf_path = os.path.join(directory_path, pdf_file)
                extracted = self.extractor.extract_from_pdf(pdf_path)
                extracted.source_file = pdf_file
                results.append(extracted)
                
                logger.info(f"Extracted with confidence: {extracted.confidence_score:.2f}")
            except Exception as e:
                logger.error(f"Error processing {pdf_file}: {e}")
                results.append(self.extractor._create_empty_result())
        
        return results
    
    def generate_extraction_report(self, results: List[ExtractedProviderData]) -> Dict:
        """Generate report on batch extraction results"""
        total = len(results)
        high_confidence = sum(1 for r in results if r.confidence_score > 0.8)
        medium_confidence = sum(1 for r in results if 0.5 <= r.confidence_score <= 0.8)
        low_confidence = sum(1 for r in results if r.confidence_score < 0.5)
        
        avg_confidence = sum(r.confidence_score for r in results) / total if total > 0 else 0
        
        return {
            'total_processed': total,
            'high_confidence': high_confidence,
            'medium_confidence': medium_confidence,
            'low_confidence': low_confidence,
            'average_confidence': round(avg_confidence, 3),
            'success_rate': round((high_confidence / total * 100), 2) if total > 0 else 0,
            'extraction_methods': {
                r.extraction_method: sum(1 for x in results if x.extraction_method == r.extraction_method)
                for r in results
            }
        }