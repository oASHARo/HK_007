import re
from datetime import datetime

class ReceiptParser:
    def __init__(self):
        # Keywords for different categories
        self.categories = {
            'Food & Dining': ['restaurant', 'cafe', 'coffee', 'pizza', 'burger', 'food', 'diner', 'bistro', 'bakery', 'mcdonald', 'kfc', 'subway', 'starbucks'],
            'Groceries': ['grocery', 'supermarket', 'mart', 'store', 'walmart', 'target', 'costco', 'whole foods', 'trader'],
            'Transport': ['uber', 'lyft', 'taxi', 'gas', 'fuel', 'station', 'shell', 'chevron', 'parking'],
            'Shopping': ['mall', 'shop', 'store', 'amazon', 'ebay', 'clothing', 'fashion', 'electronics'],
            'Entertainment': ['movie', 'cinema', 'theater', 'netflix', 'spotify', 'game', 'entertainment'],
            'Health': ['pharmacy', 'medical', 'doctor', 'hospital', 'clinic', 'cvs', 'walgreens', 'health'],
            'Utilities': ['electric', 'water', 'internet', 'phone', 'utility', 'bill'],
            'Other': []
        }
    
    def parse_receipt(self, ocr_text):
        """Parse OCR text and extract structured data"""
        data = {
            'date': self.extract_date(ocr_text),
            'total': self.extract_total(ocr_text),
            'merchant': self.extract_merchant(ocr_text),
            'items': self.extract_items(ocr_text),
            'category': 'Other',
            'raw_text': ocr_text
        }
        
        # Determine category based on merchant name
        if data['merchant']:
            data['category'] = self.categorize(data['merchant'])
        
        return data
    
    def extract_date(self, text):
        """Extract date from receipt text"""
        # Common date patterns
        patterns = [
            r'\b(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})\b',  # MM/DD/YYYY or DD-MM-YYYY
            r'\b(\d{4}[-/]\d{1,2}[-/]\d{1,2})\b',     # YYYY-MM-DD
            r'\b(\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4})\b'  # DD Month YYYY
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                date_str = match.group(1)
                # Try to standardize to YYYY-MM-DD
                try:
                    # Try different formats
                    for fmt in ['%m/%d/%Y', '%d/%m/%Y', '%Y-%m-%d', '%m-%d-%Y', '%d-%m-%Y', '%d %B %Y', '%d %b %Y']:
                        try:
                            parsed_date = datetime.strptime(date_str, fmt)
                            return parsed_date.strftime('%Y-%m-%d')
                        except:
                            continue
                except:
                    pass
        
        # If no date found, use today's date
        return datetime.now().strftime('%Y-%m-%d')
    
    def extract_total(self, text):
        """Extract total amount from receipt"""
        # Look for patterns like "TOTAL: $XX.XX" or "Total 123.45"
        patterns = [
            r'(?:TOTAL|Total|AMOUNT|Amount|BALANCE|Balance)[\s:$]*(\d+\.?\d{0,2})',
            r'(?:PAY|Pay|PAID|Paid)[\s:$]*(\d+\.?\d{0,2})',
            r'\$\s*(\d+\.\d{2})'  # Any amount with $ sign
        ]
        
        amounts = []
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                try:
                    amount = float(match)
                    if 0.01 <= amount <= 10000:  # Reasonable range
                        amounts.append(amount)
                except:
                    pass
        
        # Return the largest amount found (usually the total)
        return max(amounts) if amounts else 0.0
    
    def extract_merchant(self, text):
        """Extract merchant/store name"""
        lines = text.split('\n')
        
        # Usually merchant name is in first few lines
        if lines:
            # Get first non-empty line
            for line in lines[:5]:
                line = line.strip()
                if len(line) > 2 and not line.isdigit():
                    # Clean up the merchant name
                    merchant = re.sub(r'[^a-zA-Z0-9\s&\'-]', '', line)
                    return merchant.strip()
        
        return "Unknown Merchant"
    
    def extract_items(self, text):
        """Extract item names and prices"""
        items = []
        lines = text.split('\n')
        
        # Pattern to match item lines with prices
        # Example: "Coffee 3.50" or "Sandwich $5.99"
        pattern = r'(.+?)\s+\$?(\d+\.\d{2})'
        
        for line in lines:
            match = re.search(pattern, line)
            if match:
                item_name = match.group(1).strip()
                item_price = float(match.group(2))
                
                # Filter out lines that look like totals
                if not re.search(r'(total|tax|subtotal|amount)', item_name, re.IGNORECASE):
                    if len(item_name) > 2 and item_price < 1000:
                        items.append({
                            'name': item_name,
                            'price': item_price
                        })
        
        return items
    
    def categorize(self, merchant_name):
        """Categorize merchant into spending category"""
        merchant_lower = merchant_name.lower()
        
        for category, keywords in self.categories.items():
            for keyword in keywords:
                if keyword in merchant_lower:
                    return category
        
        return 'Other'