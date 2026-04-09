"""
Simplified QI test - use existing processed_df2.csv if available
or create minimal test dataset
"""
import pandas as pd
import json
from process_list import process_dataframes

# Load QI SharePoint data
print("Loading Quality Inspection data...")
df1 = pd.read_csv("Pull/output.csv", encoding="utf-8-sig")
print(f"df1 (SharePoint QI): {len(df1)} rows")

# Check if we have processed_df2.csv from previous run
import os
if os.path.exists("Export/processed_df2.csv"):
    print("\n✓ Using existing Export/processed_df2.csv (from previous QI run)")
    df2 = pd.read_csv("Export/processed_df2.csv")
    print(f"df2 (Redshift QI manipulated): {len(df2)} rows")
else:
    print("\n❌ Export/processed_df2.csv not found")
    print("   Run main.py first to generate QI processed data")
    exit(1)

# Load QI mappings
def load_dict(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

column_map = load_dict("Mappings/column_mapping_qi.json")
user_id_map = load_dict("Mappings/user_id_mapping.json")
always_add_user_ids = list(load_dict("Mappings/admin_user_id_mapping_qi.json").values())
identity_columns = ["finalpoc", "sm"]  # For QI
item_level_access = 'No'  # QI doesn't use item-level access

print(f"\nQI Configuration:")
print(f"  Identity columns: {identity_columns}")
print(f"  Item-level access: {item_level_access}")
print(f"  Admin user IDs ({len(always_add_user_ids)}): {always_add_user_ids}")

# Process
print("\nProcessing QI data to identify add/update/delete...")
result_df = process_dataframes(
    df1, df2,
    column_map,
    user_id_map,
    always_add_user_ids,
    item_level_access,
    identity_columns
)

# Analyze results
print("\n" + "="*70)
print("QUALITY INSPECTION PROCESSING RESULTS")
print("="*70)

action_counts = result_df['action'].value_counts()
print(f"\nTotal rows to push: {len(result_df)}")
print(f"\nBreakdown by action:")
for action, count in action_counts.items():
    print(f"  {action.upper()}: {count} rows")

# Analyze Add_UserIDs for each action type
print("\n" + "="*70)
print("Add_UserIDs ANALYSIS (Verify Fixes)")
print("="*70)

if 'add' in action_counts:
    add_df = result_df[result_df['action'] == 'add']
    print(f"\n✓ ADD rows ({len(add_df)} total):")

    # Sample
    print("  Sample:")
    for idx, row in add_df.head(3).iterrows():
        add_ids_str = str(row.get('Add_UserIDs', ''))
        add_ids = [x.strip() for x in add_ids_str.split(';') if x.strip()]
        print(f"    {row['Title']}: {len(add_ids)} users")

    # Check if admins are included
    sample_add_ids = str(add_df.iloc[0].get('Add_UserIDs', ''))
    has_admins = any(str(admin_id) in sample_add_ids for admin_id in always_add_user_ids)
    if has_admins:
        print(f"  ✓ Admins included in ADD? YES (correct for QI with no item-level access)")
    else:
        print(f"  ❌ Admins included in ADD? NO (should be YES for QI)")

if 'update' in action_counts:
    update_df = result_df[result_df['action'] == 'update']
    print(f"\n✓ UPDATE rows ({len(update_df)} total):")

    # Count empty vs non-empty Add_UserIDs
    empty_add = update_df[pd.isna(update_df['Add_UserIDs']) | (update_df['Add_UserIDs'].astype(str).str.strip() == '')].shape[0]
    non_empty_add = len(update_df) - empty_add

    print(f"  Empty Add_UserIDs: {empty_add} ({empty_add/len(update_df)*100:.1f}%)")
    print(f"  Non-empty Add_UserIDs: {non_empty_add} ({non_empty_add/len(update_df)*100:.1f}%)")

    # Sample non-empty
    mask = pd.notna(update_df['Add_UserIDs']) & (update_df['Add_UserIDs'].astype(str).str.strip() != '')
    non_empty_df = update_df[mask]

    if not non_empty_df.empty:
        print("\n  Sample UPDATE with Add_UserIDs:")
        for idx, row in non_empty_df.head(3).iterrows():
            add_ids_str = str(row.get('Add_UserIDs', ''))
            add_ids = [x.strip() for x in add_ids_str.split(';') if x.strip()]
            print(f"    {row['Title']}: {len(add_ids)} users - {add_ids_str[:50]}...")

        # Check if admins are in UPDATE Add_UserIDs (should NOT be)
        sample_update_add_ids = str(non_empty_df.iloc[0].get('Add_UserIDs', ''))
        has_admins_in_update = any(str(admin_id) in sample_update_add_ids for admin_id in always_add_user_ids)

        if has_admins_in_update:
            print(f"\n  ❌ Admins in UPDATE Add_UserIDs? YES (BUG - should be NO)")
        else:
            print(f"\n  ✓ Admins in UPDATE Add_UserIDs? NO (correct - admins only for ADD)")
    else:
        print("\n  (No UPDATE rows with Add_UserIDs)")

print("\n" + "="*70)
print("✓ QI test complete!")
print("="*70)
