# SharePoint Procurement List Manager

Synchronizes procurement and OTIF (On-Time In-Full) tracking data from AWS Redshift and CSV sources to Microsoft SharePoint lists, with automated permission management and Slack notifications.

## Features

- **Data Integration**: Fetch procurement data from AWS Redshift and local CSV files
- **OTIF Tracking**: Automated tracking of on-time, in-full delivery metrics
- **SharePoint Sync**: Push data to SharePoint lists with column mapping and system column filtering
- **Permission Management**: Batch permission assignment with user ID mapping
- **Quality Inspection**: QI list booking and tracking automation
- **Slack Notifications**: Real-time status updates via Slack webhooks
- **Data Validation**: Handles blank values, NaN normalization, and data type conversions

## Tech Stack

- **Python 3** with pandas, numpy
- **AWS Redshift** (data warehouse)
- **Microsoft SharePoint** (list storage)
- **Slack SDK** (notifications)
- **openpyxl** (Excel processing)

## Setup

1. Install dependencies:
   ```bash
   pip install pandas numpy openpyxl slack-sdk boto3 requests
   ```

2. **Configure credentials securely** (use environment variables, not hardcoded):
   - AWS Redshift credentials
   - SharePoint API credentials
   - Slack webhook URL

3. Update file paths in `main.py`:
   - `universal_path`: Set to your procurement tracker folder location
   - Query files: Ensure `Queries/` directory contains SQL files

4. Run the main sync:
   ```bash
   python main.py
   ```

## Usage

The system runs in a pipeline:

```python
# Fetch data from multiple sources
df1 = main_fetch_csv("Quality Inspection")  # CSV export
df2 = run_redshift_query(query, "otif_dash")  # Redshift query result

# Process and transform
df2_manipulated = manipulate(df2, universal_path)

# Sync to SharePoint with permissions
main(list_name, df1, df2_manipulated)

# Notify completion
send_simple_slack_message("QI List Pull-Push Successful")
```

## Project Structure

- `main.py` - Orchestration script (entry point)
- `batch_with_permissions.py` - SharePoint batch operations with permission management
- `process_list.py` - DataFrame processing and column mapping
- `manipulate_otif.py`, `manipulate.py` - Data transformation logic
- `fetch_redshift_func.py` - AWS Redshift integration
- `qi_bookings.py` - Quality Inspection booking logic
- `fetch_csv.py` - Local CSV import
- `init_pull_push.py` - SharePoint push operations
- `send_update_slack.py` - Slack notifications
- `Queries/` - SQL query files
- `Mappings/` - Reference data (vendor emails, etc.)
- `Export/` - Batch operation results and exports
- `Pull/` - Staging area for CSV data