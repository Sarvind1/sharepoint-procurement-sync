"""
Test Quality Inspection processing with Add_UserIDs fixes
"""
import pandas as pd
import json
from manipulate import manipulate
from process_list import process_dataframes

# Load fresh data
print("Loading Quality Inspection data...")
df1 = pd.read_csv("Pull/output.csv", encoding="utf-8-sig")  # SharePoint QI list
df2_raw = pd.read_csv("Pull/otif_dash.csv")  # Same Redshift query as OTIF

print(f"df1 (SharePoint QI): {len(df1)} rows")
print(f"df2_raw (Redshift): {len(df2_raw)} rows")

# Manipulate for QI
print("\nRunning QI-specific manipulation...")
universal_path = r"C:/Users/SupplierCommunicatio/OneDrive - Razor HQ GmbH & Co. KG/Razor - Chetan_Locale/Procurement Trackers"
df2 = manipulate(df2_raw, universal_path)
print(f"df2 (after QI manipulation): {len(df2)} rows")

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
print(f"  Admin user IDs: {always_add_user_ids}")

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
print("\n" + "="*60)
print("QI PROCESSING RESULTS")
print("="*60)

action_counts = result_df['action'].value_counts()
print(f"\nTotal rows to push: {len(result_df)}")
print(f"\nBreakdown by action:")
for action, count in action_counts.items():
    print(f"  {action.upper()}: {count} rows")

# Analyze Add_UserIDs
print("\n" + "="*60)
print("Add_UserIDs ANALYSIS")
print("="*60)

if 'add' in action_counts:
    add_df = result_df[result_df['action'] == 'add']
    print(f"\nADD rows ({len(add_df)} total):")
    print("  Sample Add_UserIDs:")
    for idx, row in add_df.head(3).iterrows():
        print(f"    {row['Title']}: {row.get('Add_UserIDs', 'N/A')}")

    # Check if admins are included
    sample_add_ids = str(add_df.iloc[0].get('Add_UserIDs', ''))
    has_admins = any(str(admin_id) in sample_add_ids for admin_id in always_add_user_ids)
    print(f"  ✓ Admins included in ADD? {has_admins}")

if 'update' in action_counts:
    update_df = result_df[result_df['action'] == 'update']
    print(f"\nUPDATE rows ({len(update_df)} total):")

    # Count empty vs non-empty Add_UserIDs
    empty_add = update_df[pd.isna(update_df['Add_UserIDs']) | (update_df['Add_UserIDs'].astype(str).str.strip() == '')].shape[0]
    non_empty_add = len(update_df) - empty_add

    print(f"  Empty Add_UserIDs (no permission changes): {empty_add} ({empty_add/len(update_df)*100:.1f}%)")
    print(f"  Non-empty Add_UserIDs (permissions updated): {non_empty_add} ({non_empty_add/len(update_df)*100:.1f}%)")

    # Sample
    print("\n  Sample UPDATE rows with Add_UserIDs:")
    mask = pd.notna(update_df['Add_UserIDs']) & (update_df['Add_UserIDs'].astype(str).str.strip() != '')
    non_empty_df = update_df[mask]
    if not non_empty_df.empty:
        for idx, row in non_empty_df.head(3).iterrows():
            print(f"    {row['Title']}: {row.get('Add_UserIDs', 'N/A')}")

        # Check if admins are in UPDATE Add_UserIDs (should NOT be)
        sample_update_add_ids = str(non_empty_df.iloc[0].get('Add_UserIDs', ''))
        has_admins_in_update = any(str(admin_id) in sample_update_add_ids for admin_id in always_add_user_ids)
        print(f"\n  ❌ Admins in UPDATE Add_UserIDs? {has_admins_in_update} (should be False)")

print("\n" + "="*60)
print("✓ Quality Inspection processing complete!")
print(f"✓ Results saved to Export/processed.csv")
print("="*60)
