from scraper.announcement_scraper import NSEAnnouncementScraper

s = NSEAnnouncementScraper()
res = s.fetch_announcements("RELIANCE", "20-01-2026", "20-03-2026")
if res and len(res) > 0:
    import json
    print(json.dumps(res[0]['raw_data'], indent=2))
else:
    print("No data fetched.")
