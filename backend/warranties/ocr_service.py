"""
OCR Service for extracting warranty information from receipts.
Uses Cloud OCR (OCR.space API) as primary - lightweight, no system dependencies.
Falls back to basic text extraction for PDFs with embedded text.
"""

import base64
import re
from datetime import datetime
from django.conf import settings
import requests


class ReceiptOCRService:
    """Service for processing receipt images and extracting warranty data."""

    CATEGORY_KEYWORDS = {
        'Electronics': ['laptop', 'computer', 'phone', 'mobile', 'tablet', 'camera', 'headphone',
                       'speaker', 'monitor', 'keyboard', 'mouse', 'printer', 'scanner', 'tv',
                       'television', 'smartwatch', 'earbuds', 'charger', 'electronics'],
        'Home Appliances': ['refrigerator', 'fridge', 'washing machine', 'washer', 'dryer',
                           'microwave', 'oven', 'dishwasher', 'vacuum', 'air conditioner', 'ac',
                           'heater', 'fan', 'blender', 'mixer', 'toaster', 'appliance'],
        'Furniture': ['sofa', 'couch', 'chair', 'table', 'desk', 'bed', 'mattress', 'cabinet',
                     'shelf', 'wardrobe', 'furniture', 'dresser'],
        'Automotive': ['car', 'vehicle', 'auto', 'tire', 'battery', 'automotive', 'motorcycle',
                      'bike', 'scooter'],
        'Accessories': ['watch', 'bag', 'wallet', 'belt', 'sunglasses', 'jewelry', 'accessory'],
    }

    WARRANTY_KEYWORDS = ['warranty', 'guarantee', 'coverage', 'protection plan']

    def __init__(self):
        """Initialize OCR service with Cloud OCR configuration."""
        self.use_cloud_ocr = getattr(settings, 'USE_CLOUD_OCR', False)
        self.ocr_api_key = getattr(settings, 'OCR_API_KEY', '')
        self.cloud_ocr_available = bool(self.use_cloud_ocr and self.ocr_api_key)

        if not self.cloud_ocr_available:
            print("Warning: Cloud OCR not configured. Set USE_CLOUD_OCR=True and OCR_API_KEY in settings.")

    def extract_text_from_image_cloud(self, image_path):
        """Extract text from an image using OCR.space Cloud API."""
        try:
            with open(image_path, 'rb') as f:
                image_data = base64.b64encode(f.read()).decode()

            payload = {
                'apikey': self.ocr_api_key,
                'base64Image': f'data:image/png;base64,{image_data}',
                'language': 'eng',
                'isOverlayRequired': False,
                'detectOrientation': True,
                'scale': True,
                'OCREngine': 2,
            }

            response = requests.post(
                'https://api.ocr.space/parse/image',
                data=payload,
                timeout=30
            )

            result = response.json()

            if result.get('IsErroredOnProcessing'):
                raise Exception(f"Cloud OCR error: {result.get('ErrorMessage', 'Unknown error')}")

            if result.get('ParsedResults'):
                return result['ParsedResults'][0].get('ParsedText', '')

            raise Exception("No text extracted from image")

        except requests.RequestException as e:
            raise Exception(f"Cloud OCR request failed: {e!s}")
        except Exception as e:
            raise Exception(f"Failed to extract text using cloud OCR: {e!s}")

    def extract_text_from_pdf_basic(self, pdf_path):
        """Extract text from PDF using basic Python (no external deps).
        Only works for PDFs with embedded text, not scanned images.
        """
        try:
            import PyPDF2
            text = ""
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    extracted = page.extract_text()
                    if extracted:
                        text += extracted + "\n"
            return text
        except Exception:
            return ""

    def extract_text(self, file_path, file_type):
        """Extract text from file based on type."""
        file_type = file_type.lower()

        if file_type in ['jpg', 'jpeg', 'png', 'bmp', 'tiff']:
            if self.cloud_ocr_available:
                return self.extract_text_from_image_cloud(file_path)
            raise Exception(
                "OCR not configured for images. Set USE_CLOUD_OCR=True and OCR_API_KEY in settings. "
                "See OCR_SETUP_GUIDE.md for instructions."
            )

        elif file_type == 'pdf':
            # Try basic PDF text extraction first (works for digital PDFs)
            text = self.extract_text_from_pdf_basic(file_path)
            if text.strip():
                return text
            # For scanned PDFs, would need Cloud OCR with PDF support
            if self.cloud_ocr_available:
                # OCR.space supports PDF - convert first page to image and OCR
                return self.extract_text_from_image_cloud(file_path)
            raise Exception(
                "Scanned PDF OCR requires Cloud OCR. Set USE_CLOUD_OCR=True and OCR_API_KEY. "
                "For digital PDFs with embedded text, basic extraction works automatically."
            )

        else:
            raise ValueError(f"Unsupported file type: {file_type}")

    def parse_product_name(self, text):
        """Extract product name from receipt text."""
        lines = text.split('\n')
        for line in lines[:15]:
            line = line.strip()
            if len(line) > 3 and not line.isdigit() and not re.match(r'^\d+[/\-]\d+', line):
                if not re.search(r'^\$?\d+\.?\d*$', line) and not re.search(r'receipt|invoice|bill', line, re.I):
                    if len(line) > 5:
                        return line[:100]
        return ""

    def parse_brand(self, text):
        """Extract brand name from receipt text."""
        brand_patterns = [
            r'brand[:\\s]+([A-Za-z0-9\\s]+)',
            r'manufacturer[:\\s]+([A-Za-z0-9\\s]+)',
            r'make[:\\s]+([A-Za-z0-9\\s]+)',
        ]

        for pattern in brand_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()[:50]

        words = text.split()
        for word in words[:20]:
            if word.isupper() and len(word) > 2:
                return word[:50]

        return ""

    def parse_date(self, text):
        """Extract purchase date from receipt text."""
        date_patterns = [
            r'(\d{1,2}[/\\-]\d{1,2}[/\\-]\d{2,4})',
            r'(\d{4}[/\\-]\d{1,2}[/\\-]\d{1,2})',
            r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\\s+\d{1,2},?\\s+\d{4}',
        ]

        for pattern in date_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                date_str = match.group(0)
                for fmt in ['%m/%d/%Y', '%d/%m/%Y', '%Y/%m/%d', '%m-%d-%Y', '%d-%m-%Y', '%Y-%m-%d', '%B %d, %Y', '%b %d, %Y']:
                    try:
                        parsed_date = datetime.strptime(date_str, fmt)
                        return parsed_date.strftime('%Y-%m-%d')
                    except ValueError:
                        continue

        return datetime.now().strftime('%Y-%m-%d')

    def parse_warranty_period(self, text):
        """Extract warranty period from receipt text."""
        warranty_patterns = [
            r'(\d+)\\s*year[s]?\\s*warranty',
            r'(\d+)\\s*month[s]?\\s*warranty',
            r'warranty[:\\s]+(\\d+)\\s*year[s]?',
            r'warranty[:\\s]+(\\d+)\\s*month[s]?',
            r'(\\d+)\\s*yr[s]?\\s*warranty',
        ]

        for pattern in warranty_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                period = int(match.group(1))
                if 'year' in match.group(0).lower() or 'yr' in match.group(0).lower():
                    return period * 12
                return period

        return 12

    def detect_category(self, text):
        """Auto-detect product category based on keywords."""
        text_lower = text.lower()
        category_scores = {}
        for category, keywords in self.CATEGORY_KEYWORDS.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            if score > 0:
                category_scores[category] = score

        if category_scores:
            return max(category_scores, key=category_scores.get)
        return 'Other'

    def parse_receipt(self, file_path, file_type):
        """
        Main method to parse receipt and extract warranty data.
        Returns a dictionary with extracted information.
        """
        try:
            text = self.extract_text(file_path, file_type)

            product_name = self.parse_product_name(text)
            brand = self.parse_brand(text)
            purchase_date = self.parse_date(text)
            warranty_period = self.parse_warranty_period(text)
            category = self.detect_category(text)

            return {
                'success': True,
                'extracted_text': text[:500],
                'data': {
                    'product_name': product_name,
                    'brand': brand,
                    'purchase_date': purchase_date,
                    'warranty_period': warranty_period,
                    'category': category,
                },
                'confidence': self._calculate_confidence(product_name, brand, purchase_date)
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'data': {}
            }

    def _calculate_confidence(self, product_name, brand, purchase_date):
        """Calculate confidence score based on extracted data quality."""
        score = 0
        if product_name and len(product_name) > 5:
            score += 40
        if brand and len(brand) > 2:
            score += 30
        if purchase_date:
            score += 30
        return min(score, 100)