import easyocr
import cv2
import numpy as np
from PIL import Image

class OCREngine:
    def __init__(self):
        """Initialize EasyOCR reader"""
        print("Loading OCR model... (this takes a few seconds first time)")
        self.reader = easyocr.Reader(['en'], gpu=False)
        print("OCR model loaded successfully!")
    
    def preprocess_image(self, image_path):
        """Preprocess image for better OCR results"""
        # Read image
        img = cv2.imread(image_path)
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply thresholding to make text clearer
        _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
        
        # Reduce noise
        denoised = cv2.fastNlMeansDenoising(thresh, None, 10, 7, 21)
        
        return denoised
    
    def extract_text(self, image_path):
        """Extract text from receipt image"""
        try:
            # Preprocess image
            processed_img = self.preprocess_image(image_path)
            
            # Perform OCR
            result = self.reader.readtext(processed_img)
            
            # Extract just the text from results
            extracted_text = []
            for detection in result:
                text = detection[1]
                confidence = detection[2]
                
                # Only include text with confidence > 0.5
                if confidence > 0.5:
                    extracted_text.append({
                        'text': text,
                        'confidence': confidence
                    })
            
            # Combine all text into one string
            full_text = '\n'.join([item['text'] for item in extracted_text])
            
            return {
                'success': True,
                'full_text': full_text,
                'detailed_results': extracted_text
            }
        
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'full_text': '',
                'detailed_results': []
            }
    
    def extract_text_simple(self, image_path):
        """Simple extraction without preprocessing (faster)"""
        try:
            result = self.reader.readtext(image_path)
            full_text = '\n'.join([detection[1] for detection in result])
            return full_text
        except Exception as e:
            return f"Error: {str(e)}"