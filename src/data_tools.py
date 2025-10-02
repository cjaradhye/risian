# src/data_tools.py
import pandas as pd

def read_data(path="data/claims.csv"):
    """Read claims data from CSV file"""
    return pd.read_csv(path)

def inspect_data(df):
    """Inspect the data and print summary statistics"""
    print("=" * 50)
    print("DATA INSPECTION REPORT")
    print("=" * 50)
    print("Shape:", df.shape)
    print("\nNull values:")
    print(df.isnull().sum())
    print("\nAccident Years:", sorted(df['AccidentYear'].unique()))
    print("Development Years:", sorted(df['DevYear'].unique()))
    print("\nBasic Statistics:")
    print(df[['IncrementalPaid', 'Premium']].describe())
    print("\nFirst few rows:")
    print(df.head())
    print("=" * 50)

def clean_data(df):
    """Clean and standardize the data"""
    df = df.copy()
    
    # Ensure proper data types
    df['AccidentYear'] = df['AccidentYear'].astype(int)
    df['DevYear'] = df['DevYear'].astype(int)
    df['IncrementalPaid'] = pd.to_numeric(df['IncrementalPaid'], errors='coerce').fillna(0)
    df['Premium'] = pd.to_numeric(df['Premium'], errors='coerce').fillna(0)
    
    # Remove any whitespace if present
    for col in df.select_dtypes(include=['object']).columns:
        df[col] = df[col].astype(str).str.strip()
    
    return df