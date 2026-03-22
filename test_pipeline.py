import os
from datetime import datetime
from dateutil.relativedelta import relativedelta
from pipeline.download_pipeline import FinanceAnalyzerPipeline

def test():
    print("Starting test for RELIANCE...")
    pipeline = FinanceAnalyzerPipeline("./")
    
    to_date = datetime.now()
    from_date = to_date - relativedelta(months=6) # 6 months to guarantee financial results
    
    from_str = from_date.strftime("%d-%m-%Y")
    to_str = to_date.strftime("%d-%m-%Y")
    
    def cb(msg, pct):
        print(f"[{pct*100:.0f}%] {msg}")
        
    result = pipeline.run_pipeline("RELIANCE", from_str, to_str, cb)
    print("\n--- RESULT ---")
    print(f"Status: {result['status']}")
    if 'processed_count' in result:
        print(f"Processed Count: {result['processed_count']}")
    if 'data' in result:
        for d in result['data']:
            print(f" - {d['quarter']} | {d['category']} | {os.path.basename(d['path'])}")
            
if __name__ == "__main__":
    test()
