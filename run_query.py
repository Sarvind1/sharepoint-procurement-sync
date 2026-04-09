from fetch_redshift_func import run_redshift_query

sql_query = "select * from razor_db.core.dim_product where portfolio_cluster != 'NULL'"
df = run_redshift_query(sql_query, 'dim_product_portfolio_cluster')
print(f"Fetched {len(df)} rows")
