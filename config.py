from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent

data_source = 'csv'

dir_path = BASE_DIR / 'data'
output_dir = BASE_DIR / 'reports'
log_dir = BASE_DIR / 'logs'

dataset_name = "order_*"
target_status = 'Delivered'
output_filename = "summary_report.txt"

amount_column = 'total_amount'
status_column = 'status'
expected_columns = [
    "order_id", "person_id", "order_date", "status", 
    "total_amount", "currency", "payment_method", 
    "shipping_method", "notes"
]