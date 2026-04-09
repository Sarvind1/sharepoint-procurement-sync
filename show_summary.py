import pandas as pd

df = pd.read_csv("Export/processed.csv")

print("="*70)
print("FINAL RESULTS SUMMARY")
print("="*70)
print(f"Total UPDATE rows: {len(df)}")
print()

# Count how many have empty Add_UserIDs
empty_add = df[pd.isna(df["Add_UserIDs"]) | (df["Add_UserIDs"].astype(str).str.strip() == "")].shape[0]
non_empty_add = len(df) - empty_add

print(f"UPDATE rows with Add_UserIDs:")
print(f"  Empty (no permission changes needed): {empty_add} ({empty_add/len(df)*100:.1f}%)")
print(f"  Non-empty (permissions will be updated): {non_empty_add} ({non_empty_add/len(df)*100:.1f}%)")
print()

# Sample of non-empty Add_UserIDs
print("Sample of UPDATE rows with Add_UserIDs (new users need access):")
mask = pd.notna(df["Add_UserIDs"]) & (df["Add_UserIDs"].astype(str).str.strip() != "")
non_empty_df = df[mask]
if not non_empty_df.empty:
    print(non_empty_df[["Title", "field_7", "field_63", "Add_UserIDs"]].head(5).to_string(index=False))
