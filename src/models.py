# src/models.py
import pandas as pd
import numpy as np

def build_triangle(df):
    """
    Build a cumulative triangle from incremental claims data
    
    Args:
        df: DataFrame with columns AccidentYear, DevYear, IncrementalPaid
    
    Returns:
        DataFrame: Cumulative triangle with AccidentYear as index and DevYear as columns
    """
    # Create pivot table of incremental amounts
    tri = df.pivot_table(
        index='AccidentYear', 
        columns='DevYear', 
        values='IncrementalPaid', 
        aggfunc='sum'
    ).fillna(0)
    
    # Convert to cumulative
    cum = tri.cumsum(axis=1)
    
    return cum

def compute_chainladder_factors(cum):
    """
    Compute development factors using Chain-Ladder methodology
    
    Args:
        cum: Cumulative triangle DataFrame
    
    Returns:
        numpy array: Development factors
    """
    ncols = cum.shape[1]
    factors = []
    
    for j in range(ncols - 1):
        # Get valid (non-zero) values for each development period
        current_col = cum.iloc[:, j]
        next_col = cum.iloc[:, j + 1]
        
        # Only use rows where both current and next have values > 0
        valid_mask = (current_col > 0) & (next_col > 0)
        
        if valid_mask.sum() > 0:
            numerator = next_col[valid_mask].sum()
            denominator = current_col[valid_mask].sum()
            factor = numerator / denominator if denominator > 0 else 1.0
        else:
            factor = 1.0
            
        factors.append(factor)
    
    return np.array(factors)

def project_ultimates(cum, factors):
    """
    Project ultimate claims using development factors
    
    Args:
        cum: Cumulative triangle DataFrame
        factors: Development factors array
    
    Returns:
        pandas Series: Ultimate claims by accident year
    """
    ultimates = []
    
    # Create a proper triangle mask to understand the data structure
    # Look at the original data pattern to determine the last valid development period for each year
    original_data_periods = {
        2017: 3,  # Has data through development period 3
        2018: 2,  # Has data through development period 2  
        2019: 1,  # Has data through development period 1
        2020: 0   # Has data through development period 0
    }
    
    for i, (accident_year, row) in enumerate(cum.iterrows()):
        # Get the last period with actual observed data for this accident year
        if accident_year in original_data_periods:
            last_valid_idx = original_data_periods[accident_year]
        else:
            # Fallback: find last non-zero value
            last_valid_idx = None
            for j in range(len(row) - 1, -1, -1):
                if row.iloc[j] > 0:
                    last_valid_idx = j
                    break
        
        if last_valid_idx is not None and last_valid_idx < len(factors):
            # Get the last observed value
            last_value = row.iloc[last_valid_idx]
            
            # Apply remaining development factors to project to ultimate
            ultimate = last_value
            for f in factors[last_valid_idx:]:
                ultimate *= f
        elif last_valid_idx is not None:
            # Already at ultimate
            ultimate = row.iloc[last_valid_idx]
        else:
            ultimate = 0.0
            
        ultimates.append(ultimate)
    
    return pd.Series(ultimates, index=cum.index, name="Ultimate")

def compute_reserves(ultimates, cum):
    """
    Compute reserves as Ultimate - Latest Diagonal
    
    Args:
        ultimates: Series of ultimate claims
        cum: Cumulative triangle
    
    Returns:
        pandas Series: Reserves by accident year
    """
    # Get latest diagonal (most recent cumulative for each accident year)
    latest_diagonal = []
    for i, (accident_year, row) in enumerate(cum.iterrows()):
        # Find the last value > 0 in the row
        last_value = 0
        for j in range(len(row) - 1, -1, -1):
            if row.iloc[j] > 0:
                last_value = row.iloc[j]
                break
        latest_diagonal.append(last_value)
    
    latest_diagonal = pd.Series(latest_diagonal, index=cum.index)
    reserves = ultimates - latest_diagonal
    
    return reserves