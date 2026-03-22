import os
import shutil
from typing import List, Dict
from pathlib import Path

from scraper.announcement_scraper import NSEAnnouncementScraper
from downloader.file_downloader import FileDownloader
from utils.financial_filter import filter_financial_announcements
from utils.pdf_content_classifier import extract_pdf_content
from utils.pdf_quarter_reader import QuarterReader
from utils.announcement_classifier import classify_announcement

class FinanceAnalyzerPipeline:
    def __init__(self, base_dir: str = "."):
        self.scraper = NSEAnnouncementScraper()
        self.downloader = FileDownloader(max_workers=5)
        self.base_dir = os.path.abspath(base_dir)

    def run_pipeline(self, symbol: str, from_date: str, to_date: str, ui_callback=None) -> Dict:
        """
        Runs the full pipeline:
        1. Fetch announcements
        2. Filter
        3. Download
        4. Classify & Organize
        
        ui_callback is an optional function `(status_msg, progress_pct)` for Streamlit updates.
        """
        if ui_callback: ui_callback(f"Fetching announcements for {symbol}...", 0.1)
        
        announcements = self.scraper.fetch_announcements(symbol, from_date, to_date)
        if not announcements:
            return {"status": "error", "message": "No announcements found or failed to fetch."}
            
        if ui_callback: ui_callback(f"Fetched {len(announcements)}. Filtering...", 0.2)
        
        financial_anns = filter_financial_announcements(announcements)
        if not financial_anns:
            return {"status": "success", "message": "No financial announcements found in standard timeframe.", "processed_count": 0}
            
        if ui_callback: ui_callback(f"Found {len(financial_anns)} financial announcements. Preparing downloads...", 0.3)
        
        # Deduplicate by URL
        seen_urls = set()
        unique_anns = []
        for ann in financial_anns:
            if ann["attachment_url"] not in seen_urls:
                seen_urls.add(ann["attachment_url"])
                unique_anns.append(ann)
                
        # Setup temporary download directory
        temp_dir = os.path.join(self.base_dir, "temp_downloads", symbol)
        os.makedirs(temp_dir, exist_ok=True)
        
        download_tasks = []
        for ann in unique_anns:
            filename = ann["attachment_url"].split("/")[-1]
            task = {
                "url": ann["attachment_url"],
                "path": os.path.join(temp_dir, filename),
                "metadata": ann
            }
            download_tasks.append(task)
            
        if ui_callback: ui_callback(f"Downloading {len(download_tasks)} PDFs...", 0.5)
        successful_downloads = self.downloader.download_parallel(download_tasks)
        
        if ui_callback: ui_callback(f"Processing and classifying {len(successful_downloads)} PDFs...", 0.7)
        
        # Process each file
        processed_files = []
        for task in successful_downloads:
            pdf_path = task["downloaded_path"]
            ann = task["metadata"]
            filename = os.path.basename(pdf_path)
            
            # Extract PDF Text
            pdf_text = extract_pdf_content(pdf_path, pages=3)
            
            # Determine Quarter/FY
            quarter_str = QuarterReader.process(
                text=pdf_text,
                filename=filename,
                announcement_date_str=ann["date"]
            )
            
            # Determine Category
            category = classify_announcement(
                title=ann["title"],
                description=ann["description"],
                pdf_text=pdf_text
            )
            
            # Organize
            target_dir = os.path.join(self.base_dir, "output", symbol, quarter_str, category)
            os.makedirs(target_dir, exist_ok=True)
            
            final_path = os.path.join(target_dir, filename)
            
            # Rename / Move
            try:
                shutil.move(pdf_path, final_path)
                processed_files.append({
                    "title": ann["title"],
                    "date": ann["date"],
                    "quarter": quarter_str,
                    "category": category,
                    "path": final_path,
                    "pdf_text": pdf_text
                })
            except Exception as e:
                print(f"Failed to move {pdf_path}: {e}")
                
        if ui_callback: ui_callback("Done processing!", 1.0)
        
        return {
             "status": "success",
             "processed_count": len(processed_files),
             "data": processed_files,
             "output_dir": os.path.join(self.base_dir, "output", symbol)
        }
