import json
import os
from datetime import datetime

class ReceiptDatabase:
    def __init__(self, db_file='receipts.json'):
        self.db_file = db_file
        self.data = self.load_data()
    
    def load_data(self):
        """Load receipts from JSON file"""
        if os.path.exists(self.db_file):
            try:
                with open(self.db_file, 'r') as f:
                    return json.load(f)
            except:
                return {"receipts": []}
        return {"receipts": []}
    
    def save_data(self):
        """Save receipts to JSON file"""
        with open(self.db_file, 'w') as f:
            json.dump(self.data, f, indent=2)
    
    def add_receipt(self, receipt_data):
        """Add a new receipt to database"""
        receipt_data['id'] = len(self.data['receipts']) + 1
        receipt_data['uploaded_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.data['receipts'].append(receipt_data)
        self.save_data()
        return receipt_data
    
    def get_all_receipts(self):
        """Get all receipts"""
        return self.data['receipts']
    
    def get_receipts_by_month(self, year, month):
        """Get receipts for a specific month"""
        filtered = []
        for receipt in self.data['receipts']:
            if receipt.get('date'):
                try:
                    receipt_date = datetime.strptime(receipt['date'], '%Y-%m-%d')
                    if receipt_date.year == year and receipt_date.month == month:
                        filtered.append(receipt)
                except:
                    pass
        return filtered
    
    def get_receipts_by_date_range(self, start_date, end_date):
        """Get receipts within a date range"""
        filtered = []
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d')
        
        for receipt in self.data['receipts']:
            if receipt.get('date'):
                try:
                    receipt_date = datetime.strptime(receipt['date'], '%Y-%m-%d')
                    if start <= receipt_date <= end:
                        filtered.append(receipt)
                except:
                    pass
        return filtered
    
    def delete_receipt(self, receipt_id):
        """Delete a receipt by ID"""
        self.data['receipts'] = [r for r in self.data['receipts'] if r.get('id') != receipt_id]
        self.save_data()
    
    def clear_all(self):
        """Clear all receipts (for testing)"""
        self.data = {"receipts": []}
        self.save_data()