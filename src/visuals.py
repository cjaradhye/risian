# src/visuals.py
import matplotlib
matplotlib.use('Agg')  # Use non-GUI backend to prevent thread issues
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
import io
import base64

# Ensure output directory exists
os.makedirs("outputs", exist_ok=True)

def plot_triangle_heatmap(cum, out="outputs/triangle.png"):
    """
    Plot a heatmap visualization of the cumulative triangle
    
    Args:
        cum: DataFrame containing the cumulative triangle
        out: Output file path for the plot
    """
    plt.figure(figsize=(10, 6))
    
    # Create a mask for missing values to show the triangle structure
    mask = cum.isnull() | (cum == 0)
    
    # Create the heatmap
    sns.heatmap(
        cum, 
        annot=True, 
        fmt='.0f', 
        cmap='YlOrRd',
        mask=mask,
        cbar_kws={'label': 'Cumulative Claims'},
        linewidths=0.5
    )
    
    plt.title('Cumulative Claims Development Triangle', fontsize=14, fontweight='bold')
    plt.xlabel('Development Year', fontsize=12)
    plt.ylabel('Accident Year', fontsize=12)
    plt.tight_layout()
    plt.savefig(out, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Triangle heatmap saved to {out}")

def plot_reserves(ultimates, reserves, out="outputs/reserves.png"):
    """
    Plot a bar chart showing ultimates and reserves by accident year
    
    Args:
        ultimates: Series of ultimate claims by accident year
        reserves: Series of reserves by accident year  
        out: Output file path for the plot
    """
    plt.figure(figsize=(12, 6))
    
    # Prepare data for plotting
    years = ultimates.index
    width = 0.35
    x = np.arange(len(years))
    
    # Create the bars
    plt.bar(x - width/2, ultimates.values, width, label='Ultimate Claims', 
            color='steelblue', alpha=0.8)
    plt.bar(x + width/2, reserves.values, width, label='Reserves', 
            color='coral', alpha=0.8)
    
    # Customize the plot
    plt.title('Ultimate Claims and Reserves by Accident Year', fontsize=14, fontweight='bold')
    plt.xlabel('Accident Year', fontsize=12)
    plt.ylabel('Amount', fontsize=12)
    plt.xticks(x, years)
    plt.legend()
    
    # Add value labels on bars
    for i, (ult, res) in enumerate(zip(ultimates.values, reserves.values)):
        plt.text(i - width/2, ult + 50, f'{ult:.0f}', ha='center', va='bottom', fontsize=10)
        if res > 0:
            plt.text(i + width/2, res + 50, f'{res:.0f}', ha='center', va='bottom', fontsize=10)
    
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig(out, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Reserves chart saved to {out}")

def plot_development_factors(factors, out="outputs/development_factors.png"):
    """
    Plot the development factors
    
    Args:
        factors: Array of development factors
        out: Output file path for the plot
    """
    plt.figure(figsize=(10, 6))
    
    dev_periods = [f"{i} to {i+1}" for i in range(len(factors))]
    
    plt.bar(dev_periods, factors, color='lightgreen', alpha=0.7, edgecolor='darkgreen')
    plt.title('Chain-Ladder Development Factors', fontsize=14, fontweight='bold')
    plt.xlabel('Development Period Transition', fontsize=12)
    plt.ylabel('Development Factor', fontsize=12)
    
    # Add value labels on bars
    for i, factor in enumerate(factors):
        plt.text(i, factor + 0.01, f'{factor:.4f}', ha='center', va='bottom', fontsize=11)
    
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig(out, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Development factors chart saved to {out}")

def create_summary_table(cum, factors, ultimates, reserves, out="outputs/summary_table.png"):
    """
    Create a summary table showing all key results
    
    Args:
        cum: Cumulative triangle
        factors: Development factors
        ultimates: Ultimate claims
        reserves: Reserves
        out: Output file path
    """
    fig, ax = plt.subplots(figsize=(14, 8))
    ax.axis('tight')
    ax.axis('off')
    
    # Create summary data
    summary_data = []
    for year in cum.index:
        row = cum.loc[year]
        # Find last observed value
        last_obs = 0
        last_period = 0
        for j in range(len(row) - 1, -1, -1):
            if row.iloc[j] > 0:
                last_obs = row.iloc[j]
                last_period = j
                break
        
        summary_data.append([
            int(year),
            f"{last_obs:.0f}",
            f"Period {last_period}",
            f"{ultimates[year]:.0f}",
            f"{reserves[year]:.0f}",
            f"{(reserves[year]/ultimates[year]*100):.1f}%" if ultimates[year] > 0 else "0.0%"
        ])
    
    # Add totals row
    total_ultimates = ultimates.sum()
    total_reserves = reserves.sum()
    summary_data.append([
        "TOTAL",
        "-",
        "-", 
        f"{total_ultimates:.0f}",
        f"{total_reserves:.0f}",
        f"{(total_reserves/total_ultimates*100):.1f}%"
    ])
    
    # Create table
    columns = ['Accident\nYear', 'Last Observed\nClaims', 'Last Observed\nPeriod', 
               'Ultimate\nClaims', 'Reserves', 'Reserve\nRatio']
    
    table = ax.table(cellText=summary_data, colLabels=columns, loc='center', cellLoc='center')
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1.2, 2)
    
    # Style the table
    for i in range(len(columns)):
        table[(0, i)].set_facecolor('#4CAF50')
        table[(0, i)].set_text_props(weight='bold', color='white')
    
    # Style the totals row
    for i in range(len(columns)):
        table[(len(summary_data), i)].set_facecolor('#E0E0E0')
        table[(len(summary_data), i)].set_text_props(weight='bold')
    
    plt.title('Actuarial Analysis Summary', fontsize=16, fontweight='bold', pad=20)
    
    # Add development factors as text
    factors_text = "Development Factors: " + " → ".join([f"{f:.4f}" for f in factors])
    plt.figtext(0.5, 0.1, factors_text, ha='center', fontsize=12, style='italic')
    
    plt.tight_layout()
    plt.savefig(out, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Summary table saved to {out}")

def plot_all_charts(cum, factors, ultimates, reserves):
    """
    Generate all visualization charts
    
    Args:
        cum: Cumulative triangle
        factors: Development factors
        ultimates: Ultimate claims
        reserves: Reserves
    """
    print("\n" + "="*50)
    print("GENERATING VISUALIZATIONS")
    print("="*50)
    
    plot_triangle_heatmap(cum)
    plot_reserves(ultimates, reserves)
    plot_development_factors(factors)
    create_summary_table(cum, factors, ultimates, reserves)
    
    print("="*50)