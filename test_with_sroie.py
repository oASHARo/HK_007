import os
import time
from ocr_engine import OCREngine
from parser import ReceiptParser
from database import ReceiptDatabase
from analytics import ExpenseAnalytics

def test_with_sroie_dataset(num_receipts=10):
    """Test the system with SROIE dataset images"""
    
    print("=" * 70)
    print("Testing Receipt Scanner with SROIE Dataset")
    print("=" * 70)
    
    # Initialize components
    print("\n📦 Initializing components...")
    ocr_engine = OCREngine()
    parser = ReceiptParser()
    db = ReceiptDatabase('test_receipts.json')  # Separate test database
    analytics = ExpenseAnalytics(db)
    
    # Check if SROIE dataset exists
    sroie_path = 'sroie_data/train/img'
    if not os.path.exists(sroie_path):
        print("\n❌ SROIE dataset not found!")
        print("Run: python download_dataset.py first")
        return
    
    # Get receipt images
    image_files = [f for f in os.listdir(sroie_path) if f.endswith(('.jpg', '.png'))]
    
    if not image_files:
        print("\n❌ No images found in dataset!")
        return
    
    print(f"\n✅ Found {len(image_files)} receipt images")
    print(f"🧪 Testing with {min(num_receipts, len(image_files))} receipts...\n")
    
    # Test receipts
    successful = 0
    failed = 0
    results = []
    
    for i, filename in enumerate(image_files[:num_receipts]):
        print(f"\n{'='*70}")
        print(f"Processing Receipt {i+1}/{min(num_receipts, len(image_files))}: {filename}")
        print(f"{'='*70}")
        
        image_path = os.path.join(sroie_path, filename)
        
        try:
            # Step 1: OCR
            print("🔍 Extracting text with OCR...")
            start_time = time.time()
            ocr_result = ocr_engine.extract_text(image_path)
            ocr_time = time.time() - start_time
            
            if not ocr_result['success']:
                print(f"❌ OCR failed: {ocr_result.get('error', 'Unknown error')}")
                failed += 1
                continue
            
            print(f"✅ OCR completed in {ocr_time:.2f} seconds")
            print(f"📄 Extracted {len(ocr_result['full_text'])} characters")
            
            # Step 2: Parse
            print("🔬 Parsing receipt data...")
            parsed_data = parser.parse_receipt(ocr_result['full_text'])
            
            # Step 3: Save
            parsed_data['image_path'] = image_path
            receipt = db.add_receipt(parsed_data)
            
            # Display results
            print("\n📊 Parsed Data:")
            print(f"   Merchant: {receipt['merchant']}")
            print(f"   Date: {receipt['date']}")
            print(f"   Total: ${receipt['total']:.2f}")
            print(f"   Category: {receipt['category']}")
            print(f"   Items Found: {len(receipt['items'])}")
            
            results.append({
                'filename': filename,
                'success': True,
                'merchant': receipt['merchant'],
                'total': receipt['total'],
                'category': receipt['category']
            })
            
            successful += 1
            print("\n✅ Successfully processed!")
            
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")
            results.append({
                'filename': filename,
                'success': False,
                'error': str(e)
            })
            failed += 1
        
        # Small delay to avoid overwhelming the system
        time.sleep(0.5)
    
    # Summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    print(f"\n✅ Successful: {successful}")
    print(f"❌ Failed: {failed}")
    print(f"📊 Success Rate: {(successful/(successful+failed)*100):.1f}%")
    
    # Show analytics
    if successful > 0:
        print("\n" + "=" * 70)
        print("ANALYTICS")
        print("=" * 70)
        
        # Get stats
        stats = analytics.get_all_time_stats()
        print(f"\n💰 Total Amount: ${stats['total_spent']:.2f}")
        print(f"🧾 Total Receipts: {stats['num_receipts']}")
        print(f"📈 Average per Receipt: ${stats['avg_per_receipt']:.2f}")
        
        # Category breakdown
        from datetime import datetime
        now = datetime.now()
        categories = analytics.get_category_breakdown(now.year, now.month)
        
        if categories:
            print("\n📊 Category Breakdown:")
            for cat in categories[:5]:
                print(f"   {cat['category']}: ${cat['total']:.2f}")
    
    print("\n" + "=" * 70)
    print("✅ Testing Complete!")
    print("=" * 70)
    print(f"\nTest database saved to: test_receipts.json")
    print("You can now run your Flask app and see real data!")
    

def quick_test():
    """Quick test with just 3 receipts"""
    test_with_sroie_dataset(num_receipts=3)


def full_test():
    """Full test with 50 receipts"""
    test_with_sroie_dataset(num_receipts=50)


if __name__ == "__main__":
    import sys
    
    print("\n" + "=" * 70)
    print("SROIE Dataset Testing Tool")
    print("=" * 70)
    print("\nChoose an option:")
    print("1. Quick Test (3 receipts) - Recommended for first time")
    print("2. Medium Test (10 receipts)")
    print("3. Full Test (50 receipts)")
    print("4. Custom number")
    
    choice = input("\nEnter choice (1-4): ").strip()
    
    if choice == '1':
        test_with_sroie_dataset(3)
    elif choice == '2':
        test_with_sroie_dataset(10)
    elif choice == '3':
        test_with_sroie_dataset(50)
    elif choice == '4':
        num = int(input("How many receipts to test? "))
        test_with_sroie_dataset(num)
    else:
        print("Invalid choice. Running quick test...")
        test_with_sroie_dataset(3)