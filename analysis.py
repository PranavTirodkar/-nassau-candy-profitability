import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

def load_and_clean_data(filepath):
    """Load and clean the Nassau Candy Distributor dataset."""
    df = pd.read_csv(filepath)
    
    # Convert dates
    df['Order Date'] = pd.to_datetime(df['Order Date'], format='%d-%m-%Y', errors='coerce')
    df['Ship Date'] = pd.to_datetime(df['Ship Date'], format='%d-%m-%Y', errors='coerce')
    
    # Data validation
    # Remove zero-sales or invalid profit records
    df = df[(df['Sales'] > 0) & (df['Gross Profit'].notna()) & (df['Cost'].notna()) & (df['Units'] > 0)]
    
    # Standardize product and division labels
    df['Division'] = df['Division'].str.strip().str.title()
    df['Product Name'] = df['Product Name'].str.strip()
    df['Region'] = df['Region'].str.strip().str.title()
    
    # Calculate derived metrics
    df['Gross Margin %'] = (df['Gross Profit'] / df['Sales']) * 100
    df['Profit per Unit'] = df['Gross Profit'] / df['Units']
    df['Revenue per Unit'] = df['Sales'] / df['Units']
    df['Cost per Unit'] = df['Cost'] / df['Units']
    
    # Time features
    df['Order Year'] = df['Order Date'].dt.year
    df['Order Month'] = df['Order Date'].dt.month
    df['Order Quarter'] = df['Order Date'].dt.quarter
    
    return df

def product_level_analysis(df):
    """Perform product-level profitability analysis."""
    product_metrics = df.groupby(['Product ID', 'Product Name', 'Division']).agg({
        'Sales': 'sum',
        'Units': 'sum',
        'Gross Profit': 'sum',
        'Cost': 'sum',
        'Gross Margin %': 'mean',
        'Profit per Unit': 'mean',
        'Order ID': 'nunique'
    }).reset_index()
    
    product_metrics.rename(columns={'Order ID': 'Order Count'}, inplace=True)
    product_metrics['Revenue Contribution %'] = (product_metrics['Sales'] / product_metrics['Sales'].sum()) * 100
    product_metrics['Profit Contribution %'] = (product_metrics['Gross Profit'] / product_metrics['Gross Profit'].sum()) * 100
    
    # Rankings
    product_metrics['Profit Rank'] = product_metrics['Gross Profit'].rank(ascending=False, method='min').astype(int)
    product_metrics['Margin Rank'] = product_metrics['Gross Margin %'].rank(ascending=False, method='min').astype(int)
    product_metrics['Sales Rank'] = product_metrics['Sales'].rank(ascending=False, method='min').astype(int)
    
    # Categorize products
    def categorize_product(row):
        margin = row['Gross Margin %']
        sales = row['Sales']
        profit = row['Gross Profit']
        median_margin = product_metrics['Gross Margin %'].median()
        median_sales = product_metrics['Sales'].median()
        median_profit = product_metrics['Gross Profit'].median()
        
        if margin >= median_margin and profit >= median_profit:
            return 'High-Profit / High-Margin'
        elif sales >= median_sales and margin < median_margin:
            return 'High-Sales / Low-Margin'
        elif sales < median_sales and profit < median_profit:
            return 'Low-Sales / Low-Profit'
        else:
            return 'Mixed'
    
    product_metrics['Category'] = product_metrics.apply(categorize_product, axis=1)
    
    return product_metrics

def division_level_analysis(df):
    """Perform division-level performance analysis."""
    division_metrics = df.groupby('Division').agg({
        'Sales': 'sum',
        'Units': 'sum',
        'Gross Profit': 'sum',
        'Cost': 'sum',
        'Gross Margin %': 'mean',
        'Profit per Unit': 'mean',
        'Product ID': 'nunique',
        'Order ID': 'nunique'
    }).reset_index()
    
    division_metrics.rename(columns={'Product ID': 'Product Count', 'Order ID': 'Order Count'}, inplace=True)
    division_metrics['Avg Margin'] = division_metrics['Gross Margin %']
    division_metrics['Revenue per Product'] = division_metrics['Sales'] / division_metrics['Product Count']
    division_metrics['Profit per Product'] = division_metrics['Gross Profit'] / division_metrics['Product Count']
    division_metrics['Revenue vs Profit Ratio'] = division_metrics['Sales'] / division_metrics['Gross Profit']
    
    # Identify strong vs weak divisions
    median_margin = division_metrics['Avg Margin'].median()
    division_metrics['Performance'] = division_metrics['Avg Margin'].apply(
        lambda x: 'Strong Financial Efficiency' if x >= median_margin else 'Structural Margin Issues'
    )
    
    return division_metrics

def pareto_analysis(df):
    """Perform Pareto analysis for revenue and profit concentration."""
    product_metrics = df.groupby(['Product ID', 'Product Name', 'Division']).agg({
        'Sales': 'sum',
        'Gross Profit': 'sum'
    }).reset_index()
    
    # Revenue Pareto
    product_metrics = product_metrics.sort_values('Sales', ascending=False)
    product_metrics['Cumulative Revenue %'] = (product_metrics['Sales'].cumsum() / product_metrics['Sales'].sum()) * 100
    product_metrics['Revenue Pareto'] = product_metrics['Cumulative Revenue %'] <= 80
    
    # Profit Pareto
    product_metrics_profit = product_metrics.sort_values('Gross Profit', ascending=False)
    product_metrics_profit['Cumulative Profit %'] = (product_metrics_profit['Gross Profit'].cumsum() / product_metrics_profit['Gross Profit'].sum()) * 100
    product_metrics_profit['Profit Pareto'] = product_metrics_profit['Cumulative Profit %'] <= 80
    
    # Merge
    product_metrics = product_metrics.merge(
        product_metrics_profit[['Product ID', 'Cumulative Profit %', 'Profit Pareto']], 
        on='Product ID'
    )
    
    # Count products in top 80%
    revenue_80_count = product_metrics['Revenue Pareto'].sum()
    profit_80_count = product_metrics['Profit Pareto'].sum()
    total_products = len(product_metrics)
    
    return product_metrics, revenue_80_count, profit_80_count, total_products

def cost_structure_diagnostics(df):
    """Analyze cost structure and identify margin risks."""
    product_cost = df.groupby(['Product ID', 'Product Name', 'Division']).agg({
        'Sales': 'sum',
        'Cost': 'sum',
        'Gross Profit': 'sum',
        'Gross Margin %': 'mean',
        'Profit per Unit': 'mean',
        'Units': 'sum'
    }).reset_index()
    
    # Cost vs Sales ratio
    product_cost['Cost to Sales Ratio'] = product_cost['Cost'] / product_cost['Sales']
    
    # Flag margin risks
    median_margin = product_cost['Gross Margin %'].median()
    median_cost_ratio = product_cost['Cost to Sales Ratio'].median()
    
    def flag_risk(row):
        flags = []
        if row['Gross Margin %'] < median_margin:
            flags.append('Low Margin')
        if row['Cost to Sales Ratio'] > median_cost_ratio:
            flags.append('Cost Heavy')
        if row['Gross Margin %'] < 20:
            flags.append('Critical Margin Risk')
        if row['Profit per Unit'] < 0:
            flags.append('Negative Unit Profit')
        return '; '.join(flags) if flags else 'Healthy'
    
    product_cost['Risk Flags'] = product_cost.apply(flag_risk, axis=1)
    
    return product_cost

def regional_analysis(df):
    """Analyze performance by region and state."""
    region_metrics = df.groupby('Region').agg({
        'Sales': 'sum',
        'Gross Profit': 'sum',
        'Gross Margin %': 'mean',
        'Product ID': 'nunique',
        'Order ID': 'nunique'
    }).reset_index()
    region_metrics['Margin Rank'] = region_metrics['Gross Margin %'].rank(ascending=False).astype(int)
    
    state_metrics = df.groupby(['State/Province', 'Region']).agg({
        'Sales': 'sum',
        'Gross Profit': 'sum',
        'Gross Margin %': 'mean',
        'Order ID': 'nunique'
    }).reset_index()
    state_metrics['Margin Rank'] = state_metrics['Gross Margin %'].rank(ascending=False).astype(int)
    
    return region_metrics, state_metrics

def temporal_analysis(df):
    """Analyze trends over time."""
    monthly = df.groupby(['Order Year', 'Order Month']).agg({
        'Sales': 'sum',
        'Gross Profit': 'sum',
        'Gross Margin %': 'mean',
        'Units': 'sum'
    }).reset_index()
    monthly['Period'] = monthly['Order Year'].astype(str) + '-' + monthly['Order Month'].astype(str).str.zfill(2)
    
    quarterly = df.groupby(['Order Year', 'Order Quarter']).agg({
        'Sales': 'sum',
        'Gross Profit': 'sum',
        'Gross Margin %': 'mean'
    }).reset_index()
    quarterly['Period'] = quarterly['Order Year'].astype(str) + '-Q' + quarterly['Order Quarter'].astype(str)
    
    return monthly, quarterly

def generate_insights(df, product_metrics, division_metrics, pareto_metrics, cost_diagnostics, region_metrics):
    """Generate key insights and recommendations."""
    insights = []
    
    # Top performers
    top_profit = product_metrics.nlargest(5, 'Gross Profit')
    top_margin = product_metrics.nlargest(5, 'Gross Margin %')
    
    # Problem products
    low_margin_high_sales = product_metrics[
        (product_metrics['Sales'] > product_metrics['Sales'].median()) & 
        (product_metrics['Gross Margin %'] < product_metrics['Gross Margin %'].median())
    ]
    
    critical_risk = cost_diagnostics[cost_diagnostics['Risk Flags'].str.contains('Critical')]
    
    # Division insights
    best_division = division_metrics.loc[division_metrics['Avg Margin'].idxmax()]
    worst_division = division_metrics.loc[division_metrics['Avg Margin'].idxmin()]
    
    # Pareto insights
    revenue_80_pct = (pareto_metrics[pareto_metrics['Revenue Pareto']].shape[0] / len(pareto_metrics)) * 100
    profit_80_pct = (pareto_metrics[pareto_metrics['Profit Pareto']].shape[0] / len(pareto_metrics)) * 100
    
    insights.append({
        'category': 'Top Performers',
        'details': f"Top 5 products by profit: {', '.join(top_profit['Product Name'].tolist())}"
    })
    insights.append({
        'category': 'Margin Leaders',
        'details': f"Top 5 products by margin: {', '.join(top_margin['Product Name'].tolist())}"
    })
    insights.append({
        'category': 'Margin Risk',
        'details': f"{len(low_margin_high_sales)} products have high sales but below-median margins"
    })
    insights.append({
        'category': 'Critical Risk Products',
        'details': f"{len(critical_risk)} products flagged with critical margin risk (<20% margin)"
    })
    insights.append({
        'category': 'Division Performance',
        'details': f"Best: {best_division['Division']} ({best_division['Avg Margin']:.1f}% avg margin) | Worst: {worst_division['Division']} ({worst_division['Avg Margin']:.1f}% avg margin)"
    })
    insights.append({
        'category': 'Concentration Risk',
        'details': f"Revenue: {revenue_80_pct:.1f}% of products drive 80% of revenue | Profit: {profit_80_pct:.1f}% of products drive 80% of profit"
    })
    
    return insights

def main():
    print("Loading and cleaning data...")
    df = load_and_clean_data(r"D:\uf p1\Nassau Candy Distributor.csv")
    print(f"Data loaded: {len(df)} records, {df['Product ID'].nunique()} products, {df['Division'].nunique()} divisions")
    
    print("\nRunning product-level analysis...")
    product_metrics = product_level_analysis(df)
    
    print("Running division-level analysis...")
    division_metrics = division_level_analysis(df)
    
    print("Running Pareto analysis...")
    pareto_metrics, rev_80, prof_80, total = pareto_analysis(df)
    
    print("Running cost structure diagnostics...")
    cost_diagnostics = cost_structure_diagnostics(df)
    
    print("Running regional analysis...")
    region_metrics, state_metrics = regional_analysis(df)
    
    print("Running temporal analysis...")
    monthly, quarterly = temporal_analysis(df)
    
    print("Generating insights...")
    insights = generate_insights(df, product_metrics, division_metrics, pareto_metrics, cost_diagnostics, region_metrics)
    
    # Save results
    product_metrics.to_csv(r"D:\uf p1\product_metrics.csv", index=False)
    division_metrics.to_csv(r"D:\uf p1\division_metrics.csv", index=False)
    pareto_metrics.to_csv(r"D:\uf p1\pareto_metrics.csv", index=False)
    cost_diagnostics.to_csv(r"D:\uf p1\cost_diagnostics.csv", index=False)
    region_metrics.to_csv(r"D:\uf p1\region_metrics.csv", index=False)
    state_metrics.to_csv(r"D:\uf p1\state_metrics.csv", index=False)
    monthly.to_csv(r"D:\uf p1\monthly_metrics.csv", index=False)
    quarterly.to_csv(r"D:\uf p1\quarterly_metrics.csv", index=False)
    df.to_csv(r"D:\uf p1\cleaned_data.csv", index=False)
    
    print("\n=== KEY INSIGHTS ===")
    for insight in insights:
        print(f"[{insight['category']}] {insight['details']}")
    
    print("\nAnalysis complete! All metrics saved as CSV files.")
    return df, product_metrics, division_metrics, pareto_metrics, cost_diagnostics, region_metrics, state_metrics, monthly, quarterly, insights

if __name__ == "__main__":
    main()