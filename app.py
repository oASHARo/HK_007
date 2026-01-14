from flask import Flask, render_template, request, jsonify
import os
from datetime import datetime
from werkzeug.utils import secure_filename

# Import our custom modules
from ocr_engine import OCREngine
from parser import ReceiptParser
from database import ReceiptDatabase
from analytics import ExpenseAnalytics

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize components
print("Initializing Receipt Scanner System...")
ocr_engine = OCREngine()
parser = ReceiptParser()
db = ReceiptDatabase()
analytics = ExpenseAnalytics(db)
print("System ready!")

# Allowed file extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_receipt():
    """Handle receipt image upload and processing"""
    try:
        # Check if file was uploaded
        if 'receipt' not in request.files:
            return jsonify({'success': False, 'error': 'No file uploaded'}), 400
        
        file = request.files['receipt']
        
        # Check if file has a name
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        
        # Check if file type is allowed
        if not allowed_file(file.filename):
            return jsonify({'success': False, 'error': 'Invalid file type. Please upload an image.'}), 400
        
        # Save the file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_filename = f"{timestamp}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)
        
        # Step 1: Extract text from image using OCR
        print(f"Processing receipt: {unique_filename}")
        ocr_result = ocr_engine.extract_text(filepath)
        
        if not ocr_result['success']:
            return jsonify({
                'success': False,
                'error': 'Failed to extract text from image'
            }), 500
        
        # Step 2: Parse the extracted text
        parsed_data = parser.parse_receipt(ocr_result['full_text'])
        
        # Step 3: Save to database
        parsed_data['image_path'] = filepath
        receipt = db.add_receipt(parsed_data)
        
        return jsonify({
            'success': True,
            'message': 'Receipt processed successfully!',
            'receipt': receipt
        })
    
    except Exception as e:
        print(f"Error processing receipt: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500

@app.route('/api/receipts', methods=['GET'])
def get_receipts():
    """Get all receipts"""
    try:
        receipts = db.get_all_receipts()
        return jsonify({
            'success': True,
            'receipts': receipts
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/summary', methods=['GET'])
def get_summary():
    """Get monthly summary"""
    try:
        # Get current month and year from query params or use current date
        year = request.args.get('year', type=int)
        month = request.args.get('month', type=int)
        
        if not year or not month:
            now = datetime.now()
            year = now.year
            month = now.month
        
        summary = analytics.get_monthly_summary(year, month)
        return jsonify({
            'success': True,
            'summary': summary,
            'year': year,
            'month': month
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/categories', methods=['GET'])
def get_categories():
    """Get category breakdown"""
    try:
        year = request.args.get('year', type=int)
        month = request.args.get('month', type=int)
        
        if not year or not month:
            now = datetime.now()
            year = now.year
            month = now.month
        
        breakdown = analytics.get_category_breakdown(year, month)
        return jsonify({
            'success': True,
            'categories': breakdown
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/trend', methods=['GET'])
def get_trend():
    """Get spending trend"""
    try:
        months = request.args.get('months', default=6, type=int)
        trend = analytics.get_spending_trend(months)
        return jsonify({
            'success': True,
            'trend': trend
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/alerts', methods=['GET'])
def get_alerts():
    """Get spending alerts"""
    try:
        year = request.args.get('year', type=int)
        month = request.args.get('month', type=int)
        
        if not year or not month:
            now = datetime.now()
            year = now.year
            month = now.month
        
        alerts = analytics.generate_alerts(year, month)
        return jsonify({
            'success': True,
            'alerts': alerts
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/top-merchants', methods=['GET'])
def get_top_merchants():
    """Get top merchants"""
    try:
        year = request.args.get('year', type=int)
        month = request.args.get('month', type=int)
        limit = request.args.get('limit', default=5, type=int)
        
        if not year or not month:
            now = datetime.now()
            year = now.year
            month = now.month
        
        merchants = analytics.get_top_merchants(year, month, limit)
        return jsonify({
            'success': True,
            'merchants': merchants
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get all-time statistics"""
    try:
        stats = analytics.get_all_time_stats()
        return jsonify({
            'success': True,
            'stats': stats
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/delete/<int:receipt_id>', methods=['DELETE'])
def delete_receipt(receipt_id):
    """Delete a receipt"""
    try:
        db.delete_receipt(receipt_id)
        return jsonify({
            'success': True,
            'message': 'Receipt deleted successfully'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    print("\n" + "="*50)
    print("Receipt Scanner System Started!")
    print("Open your browser and go to: http://127.0.0.1:5000")
    print("="*50 + "\n")
    app.run(debug=True, host='0.0.0.0', port=5000)