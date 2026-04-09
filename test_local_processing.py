"""
Test script to generate add/update/delete CSV locally
Uses existing pulled data from Pull/ folder
"""
import pandas as pd
import json
from process_list import process_dataframes
from manipulate_otif import manipulate

# Load existing data
print("Loading existing pulled data...")
df1 = pd.read_csv("Pull/output.csv", encoding="utf-8-sig")  # SharePoint list data

# For OTIF, we need all 4 dataframes for manipulation
df2_raw = pd.read_csv("Pull/otif_dash.csv")
df3_raw = pd.read_csv("Pull/otif_tracker.csv")
df4_raw = pd.read_csv("Pull/rgbit_netsuite.csv")
df5_raw = pd.read_csv("Pull/shipment_telex.csv")

print(f"df1 (SharePoint): {len(df1)} rows")
print(f"df2_raw (Redshift otif_dash): {len(df2_raw)} rows")
print(f"df3_raw (Redshift otif_tracker): {len(df3_raw)} rows")
print(f"df4_raw (Redshift rgbit_netsuite): {len(df4_raw)} rows")
print(f"df5_raw (Redshift shipment_telex): {len(df5_raw)} rows")

# Manipulate df2 to create Title column (otif_id)
print("\nRunning manipulate function to process Redshift data...")
df2 = manipulate(df2_raw, df3_raw, df4_raw, df5_raw)
print(f"df2 (after manipulation): {len(df2)} rows")

# Load mappings
def load_dict(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

column_map = load_dict("Mappings/column_mapping_otif.json")
user_id_map = load_dict("Mappings/user_id_mapping.json")
always_add_user_ids = list(load_dict("Mappings/admin_user_id_mapping.json").values())
identity_columns = ["field_7", "field_63"]  # For OTIF
item_level_access = 'Yes'

print("\nProcessing data to identify add/update/delete...")

# Process
result_df = process_dataframes(
    df1, df2,
    column_map,
    user_id_map,
    always_add_user_ids,
    item_level_access,
    identity_columns
)

# Analyze results
print("\n" + "="*60)
print("RESULTS SUMMARY")
print("="*60)

action_counts = result_df['action'].value_counts()
print(f"\nTotal rows to push: {len(result_df)}")
print(f"\nBreakdown by action:")
for action, count in action_counts.items():
    print(f"  {action.upper()}: {count} rows")

# Show sample of each action type
print("\n" + "="*60)
print("SAMPLE ROWS BY ACTION")
print("="*60)

for action in ['add', 'update', 'delete']:
    if action in action_counts:
        print(f"\n{action.upper()} - Sample (first 3):")
        sample = result_df[result_df['action'] == action].head(3)
        print(sample[['Title', 'action', 'field_7', 'field_63', 'Add_UserIDs']].to_string())

# Save separate CSV files for each action
print("\n" + "="*60)
print("SAVING SEPARATE CSV FILES")
print("="*60)

for action in ['add', 'update', 'delete']:
    if action in action_counts:
        subset = result_df[result_df['action'] == action]
        filename = f"Export/{action}_rows.csv"
        subset.to_csv(filename, index=False, encoding="utf-8")
        print(f"✓ {action.upper()}: {len(subset)} rows → {filename}")

print("\n✓ All files saved to Export/ folder")
print(f"✓ Full output: Export/processed.csv ({len(result_df)} rows)")
