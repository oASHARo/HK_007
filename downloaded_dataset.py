import os
import zipfile
from kaggle.api.kaggle_api_extended import KaggleApi

class DatasetDownloader:
    def __init__(self):
        self.api = KaggleApi()
        self.api.authenticate()
        self.dataset_name = 'urbikn/sroie-datasetv2'
        self.download_path = 'sroie_data'
        
    def download_dataset(self):
        """Download SROIE dataset from Kaggle"""
        print("=" * 60)
        print("Downloading SROIE Dataset from Kaggle...")
        print("=" * 60)
        
        # Create download directory
        os.makedirs(self.download_path, exist_ok=True)
        
        try:
            # Download dataset
            print(f"\n📥 Downloading dataset: {self.dataset_name}")
            print("⏳ This may take a few minutes (dataset is ~200MB)...\n")
            
            self.api.dataset_download_files(
                self.dataset_name,
                path=self.download_path,
                unzip=True,
                quiet=False
            )
            
            print("\n✅ Dataset downloaded successfully!")
            print(f"📁 Location: {os.path.abspath(self.download_path)}")
            
            # Show dataset structure
            self.show_dataset_info()
            
            return True
            
        except Exception as e:
            print(f"\n❌ Error downloading dataset: {str(e)}")
            print("\nTroubleshooting:")
            print("1. Make sure kaggle.json is in C:\\Users\\YourName\\.kaggle\\")
            print("2. Verify your Kaggle API credentials are correct")
            print("3. Check your internet connection")
            return False
    
    def show_dataset_info(self):
        """Display information about downloaded dataset"""
        print("\n" + "=" * 60)
        print("Dataset Structure:")
        print("=" * 60)
        
        # Count images
        train_img_path = os.path.join(self.download_path, 'train', 'img')
        test_img_path = os.path.join(self.download_path, 'test', 'img')
        
        train_count = 0
        test_count = 0
        
        if os.path.exists(train_img_path):
            train_count = len([f for f in os.listdir(train_img_path) if f.endswith(('.jpg', '.png'))])
            
        if os.path.exists(test_img_path):
            test_count = len([f for f in os.listdir(test_img_path) if f.endswith(('.jpg', '.png'))])
        
        print(f"\n📊 Training Images: {train_count}")
        print(f"📊 Test Images: {test_count}")
        print(f"📊 Total Images: {train_count + test_count}")
        
        print("\n📂 Folder Structure:")
        print(f"   {self.download_path}/")
        print(f"   ├── train/")
        print(f"   │   └── img/  ({train_count} receipt images)")
        print(f"   └── test/")
        print(f"       └── img/  ({test_count} receipt images)")
        
        print("\n" + "=" * 60)
    
    def get_sample_images(self, num_samples=5):
        """Get paths to sample receipt images"""
        train_img_path = os.path.join(self.download_path, 'train', 'img')
        
        if not os.path.exists(train_img_path):
            return []
        
        image_files = [f for f in os.listdir(train_img_path) if f.endswith(('.jpg', '.png'))]
        sample_files = image_files[:num_samples]
        
        return [os.path.join(train_img_path, f) for f in sample_files]
    
    def dataset_exists(self):
        """Check if dataset is already downloaded"""
        train_path = os.path.join(self.download_path, 'train', 'img')
        return os.path.exists(train_path) and len(os.listdir(train_path)) > 0


def main():
    """Main function to download and verify dataset"""
    downloader = DatasetDownloader()
    
    # Check if already downloaded
    if downloader.dataset_exists():
        print("✅ Dataset already exists!")
        downloader.show_dataset_info()
        
        response = input("\nDo you want to re-download? (y/n): ")
        if response.lower() != 'y':
            print("Skipping download.")
            return
    
    # Download dataset
    success = downloader.download_dataset()
    
    if success:
        print("\n" + "=" * 60)
        print("✅ Setup Complete!")
        print("=" * 60)
        print("\nNext Steps:")
        print("1. Run your Flask app: python app.py")
        print("2. Go to http://127.0.0.1:5000")
        print("3. Upload images from: sroie_data/train/img/")
        print("4. Test your receipt scanner!")
        print("\n" + "=" * 60)


if __name__ == "__main__":
    main()