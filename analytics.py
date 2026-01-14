import pandas as pd
from datetime import datetime, timedelta
from collections import defaultdict

class ExpenseAnalytics:
    def __init__(self, database):
        self.db = database
    
    def get_monthly_summary(self, year, month):
        """Generate monthly expense summary"""
        receipts = self.db.get_receipts_by_month(year, month)
        
        if not receipts:
            return {
                'total_spent': 0,
                'num_transactions': 0,
                'avg_transaction': 0,
                'top_merchant': 'N/A',
                'top_category': 'N/A',
                'receipts': []
            }
        
        df = pd.DataFrame(receipts)
        
        total_spent = df['total'].sum()
        num_transactions = len(df)
        avg_transaction = df['total'].mean()
        
        # Get top merchant
        top_merchant = df['merchant'].mode()[0] if len(df) > 0 else 'N/A'
        
        # Get top category
        category_counts = df['category'].value_counts()
        top_category = category_counts.index[0] if len(category_counts) > 0 else 'N/A'
        
        return {
            'total_spent': round(total_spent, 2),
            'num_transactions': num_transactions,
            'avg_transaction': round(avg_transaction, 2),
            'top_merchant': top_merchant,
            'top_category': top_category,
            'receipts': receipts
        }
    
    def get_category_breakdown(self, year, month):
        """Get spending breakdown by category"""
        receipts = self.db.get_receipts_by_month(year, month)
        
        if not receipts:
            return {}
        
        category_totals = defaultdict(float)
        
        for receipt in receipts:
            category = receipt.get('category', 'Other')
            amount = receipt.get('total', 0)
            category_totals[category] += amount
        
        # Convert to list of dictionaries for frontend
        breakdown = []
        for category, total in category_totals.items():
            breakdown.append({
                'category': category,
                'total': round(total, 2)
            })
        
        # Sort by total (highest first)
        breakdown.sort(key=lambda x: x['total'], reverse=True)
        
        return breakdown
    
    def get_spending_trend(self, months=6):
        """Get spending trend for last N months"""
        trend = []
        today = datetime.now()
        
        for i in range(months):
            # Calculate month and year
            target_date = today - timedelta(days=30 * i)
            year = target_date.year
            month = target_date.month
            
            # Get receipts for that month
            receipts = self.db.get_receipts_by_month(year, month)
            total = sum([r.get('total', 0) for r in receipts])
            
            trend.append({
                'month': target_date.strftime('%b %Y'),
                'total': round(total, 2)
            })
        
        # Reverse to show oldest first
        trend.reverse()
        return trend
    
    def get_top_merchants(self, year, month, limit=5):
        """Get top merchants by spending"""
        receipts = self.db.get_receipts_by_month(year, month)
        
        if not receipts:
            return []
        
        merchant_totals = defaultdict(float)
        
        for receipt in receipts:
            merchant = receipt.get('merchant', 'Unknown')
            amount = receipt.get('total', 0)
            merchant_totals[merchant] += amount
        
        # Convert to list and sort
        top_merchants = []
        for merchant, total in merchant_totals.items():
            top_merchants.append({
                'merchant': merchant,
                'total': round(total, 2)
            })
        
        top_merchants.sort(key=lambda x: x['total'], reverse=True)
        return top_merchants[:limit]
    
    def generate_alerts(self, year, month):
        """Generate spending alerts"""
        alerts = []
        
        # Get current month summary
        current = self.get_monthly_summary(year, month)
        
        # Get previous month summary
        prev_date = datetime(year, month, 1) - timedelta(days=1)
        previous = self.get_monthly_summary(prev_date.year, prev_date.month)
        
        if current['total_spent'] == 0:
            return alerts
        
        # Alert 1: Spending increased by more than 20%
        if previous['total_spent'] > 0:
            increase_pct = ((current['total_spent'] - previous['total_spent']) / previous['total_spent']) * 100
            
            if increase_pct > 20:
                alerts.append({
                    'type': 'warning',
                    'message': f"⚠️ Spending up {round(increase_pct, 1)}% from last month!",
                    'value': round(increase_pct, 1)
                })
            elif increase_pct < -20:
                alerts.append({
                    'type': 'success',
                    'message': f"✅ Great job! Spending down {round(abs(increase_pct), 1)}% from last month!",
                    'value': round(increase_pct, 1)
                })
        
        # Alert 2: High average transaction
        if current['avg_transaction'] > 100:
            alerts.append({
                'type': 'info',
                'message': f"💰 Your average transaction is ${round(current['avg_transaction'], 2)}",
                'value': round(current['avg_transaction'], 2)
            })
        
        # Alert 3: Many transactions
        if current['num_transactions'] > 30:
            alerts.append({
                'type': 'info',
                'message': f"🛒 You made {current['num_transactions']} transactions this month",
                'value': current['num_transactions']
            })
        
        # Alert 4: Check for dominant category (>50% of spending)
        category_breakdown = self.get_category_breakdown(year, month)
        if category_breakdown:
            top_category = category_breakdown[0]
            category_pct = (top_category['total'] / current['total_spent']) * 100
            
            if category_pct > 50:
                alerts.append({
                    'type': 'info',
                    'message': f"📊 {top_category['category']} accounts for {round(category_pct, 1)}% of your spending",
                    'value': round(category_pct, 1)
                })
        
        return alerts
    
    def get_all_time_stats(self):
        """Get all-time statistics"""
        all_receipts = self.db.get_all_receipts()
        
        if not all_receipts:
            return {
                'total_spent': 0,
                'num_receipts': 0,
                'avg_per_receipt': 0
            }
        
        total_spent = sum([r.get('total', 0) for r in all_receipts])
        num_receipts = len(all_receipts)
        avg_per_receipt = total_spent / num_receipts if num_receipts > 0 else 0
        
        return {
            'total_spent': round(total_spent, 2),
            'num_receipts': num_receipts,
            'avg_per_receipt': round(avg_per_receipt, 2)
        }