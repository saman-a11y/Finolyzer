import os
import requests
import concurrent.futures
from typing import List, Dict, Optional
from pathlib import Path

class FileDownloader:
    """Handles parallel downloading of PDFs."""

    def __init__(self, max_workers: int = 5):
        self.max_workers = max_workers
        self.session = requests.Session()
        self.session.headers.update({
             "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
             "Accept": "*/*",
             "Referer": "https://www.nseindia.com/companies-listing/corporate-filings-announcements"
        })

    def download_file(self, url: str, target_path: str) -> Optional[str]:
        """
        Downloads a single file from the URL to target_path.
        Returns target_path if successful, None if failed.
        """
        try:
            # Check if file already exists
            if os.path.exists(target_path):
                # We could check file size, but for now just skip re-download
                return target_path
                
            # Ensure directory exists
            os.makedirs(os.path.dirname(target_path), exist_ok=True)
            
            response = self.session.get(url, stream=True, timeout=20)
            response.raise_for_status()
            
            with open(target_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            return target_path
            
        except Exception as e:
            print(f"Warning: Failed to download {url}: {e}")
            return None

    def download_parallel(self, download_tasks: List[Dict]) -> List[Dict]:
        """
        Downloads multiple files in parallel using ThreadPoolExecutor.
        Takes a list of dictionaries like: {"url": "...", "path": "...", "metadata": {...}}
        Returns the list of successfully downloaded tasks, modifying them to indicate completion.
        """
        successful_downloads = []
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_task = {
                executor.submit(self.download_file, task["url"], task["path"]): task
                for task in download_tasks
            }
            
            for future in concurrent.futures.as_completed(future_to_task):
                task = future_to_task[future]
                try:
                    res_path = future.result()
                    if res_path:
                        task["downloaded_path"] = res_path
                        successful_downloads.append(task)
                except Exception as exc:
                    print(f"Download {task['url']} generated an exception: {exc}")
                    
        return successful_downloads
