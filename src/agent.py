# src/agent.py
import os
import json
import pandas as pd
from datetime import datetime
from src.data_tools import read_data, inspect_data, clean_data
from src.models import build_triangle, compute_chainladder_factors, project_ultimates, compute_reserves
from src.visuals import plot_all_charts

# LLM Integration (with fallback if no API key)
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

def summarize_data(df):
    """
    Create a concise summary of the dataset for LLM analysis
    
    Args:
        df: DataFrame containing the claims data
    
    Returns:
        str: Summary text
    """
    summary = f"""
ACTUARIAL DATASET SUMMARY:
- Total records: {len(df)}
- Accident years: {sorted(df['AccidentYear'].unique())}
- Development periods: {sorted(df['DevYear'].unique())}
- Total incremental paid: ${df['IncrementalPaid'].sum():,.0f}
- Average incremental per record: ${df['IncrementalPaid'].mean():.0f}
- Missing values: {df.isnull().sum().sum()}
- Triangle shape: {len(df['AccidentYear'].unique())} accident years × {len(df['DevYear'].unique())} development periods
- Data completeness: {(df['IncrementalPaid'] > 0).sum()}/{len(df)} records with positive claims
"""
    return summary.strip()

def llm_decide_model(summary):
    """
    Use LLM to decide which actuarial model to use
    
    Args:
        summary: Data summary string
    
    Returns:
        dict: Decision with model and reason
    """
    if not OPENAI_AVAILABLE or not os.getenv("OPENAI_API_KEY"):
        print("🤖 LLM Agent: No OpenAI API key found, using rule-based decision")
        return rule_based_model_decision(summary)
    
    try:
        client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
        prompt = f"""You are an expert actuarial analyst. Given this dataset summary, choose the most appropriate model:

{summary}

Available models:
- CHAINLADDER: Traditional chain-ladder method for claims reserving
- MACK: Mack's chain-ladder with error estimation  
- BORNFERG: Bornhuetter-Ferguson method

Choose ONE model and provide a brief technical reason. Respond with valid JSON only:
{{"model": "CHAINLADDER", "reason": "Brief technical justification"}}"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert actuarial analyst. Respond with valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            temperature=0,
            max_tokens=150
        )
        
        result = json.loads(response.choices[0].message.content)
        print(f"🤖 LLM Agent: Selected {result['model']} - {result['reason']}")
        return result
        
    except Exception as e:
        print(f"🤖 LLM Agent: Error calling OpenAI API: {e}")
        print("🤖 LLM Agent: Falling back to rule-based decision")
        return rule_based_model_decision(summary)

def rule_based_model_decision(summary):
    """
    Fallback rule-based model selection
    
    Args:
        summary: Data summary string
    
    Returns:
        dict: Decision with model and reason
    """
    return {
        "model": "CHAINLADDER",
        "reason": "Standard chain-ladder method suitable for traditional triangle data with clear development pattern"
    }

def llm_explain_results(cum, factors, ultimates, reserves):
    """
    Use LLM to generate a natural language explanation of the results
    
    Args:
        cum: Cumulative triangle
        factors: Development factors
        ultimates: Ultimate claims
        reserves: Reserves
    
    Returns:
        str: Natural language explanation
    """
    results_summary = f"""
ACTUARIAL ANALYSIS RESULTS:

Triangle Shape: {cum.shape[0]} accident years, {cum.shape[1]} development periods

Development Factors: {[f'{f:.4f}' for f in factors]}

Ultimate Claims by Year:
{ultimates.to_string()}

Reserves by Year:
{reserves.to_string()}

Total Reserve: ${reserves.sum():,.0f}
Reserve Ratio: {(reserves.sum()/ultimates.sum()*100):.1f}%
"""

    if not OPENAI_AVAILABLE or not os.getenv("OPENAI_API_KEY"):
        return generate_rule_based_explanation(cum, factors, ultimates, reserves)
    
    try:
        client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
        prompt = f"""You are a senior actuarial consultant preparing a brief executive summary. 

Analyze these Chain-Ladder results and write 2-3 professional paragraphs explaining:
1. The key findings and reserve estimate
2. The methodology and development pattern
3. Any notable insights or recommendations

{results_summary}

Write in a professional, consultant-like tone suitable for senior management."""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a senior actuarial consultant. Write professional, concise explanations."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=400
        )
        
        explanation = response.choices[0].message.content
        print("🤖 LLM Agent: Generated executive summary")
        return explanation
        
    except Exception as e:
        print(f"🤖 LLM Agent: Error generating explanation: {e}")
        return generate_rule_based_explanation(cum, factors, ultimates, reserves)

def generate_rule_based_explanation(cum, factors, ultimates, reserves):
    """
    Generate a rule-based explanation when LLM is not available
    
    Returns:
        str: Professional explanation
    """
    total_reserves = reserves.sum()
    total_ultimates = ultimates.sum()
    reserve_ratio = (total_reserves / total_ultimates * 100) if total_ultimates > 0 else 0
    
    explanation = f"""
EXECUTIVE SUMMARY - ACTUARIAL RESERVE ANALYSIS

Our Chain-Ladder analysis of the claims portfolio indicates a total reserve requirement of ${total_reserves:,.0f}, representing {reserve_ratio:.1f}% of ultimate claims. The analysis covered {cum.shape[0]} accident years with development patterns tracked through {cum.shape[1]} periods.

The development factors show a typical claims settlement pattern, with factors of {', '.join([f'{f:.3f}' for f in factors])} across successive development periods. This indicates {'' if factors[0] > 1.5 else 'relatively stable'} early development with {'rapid' if factors[-1] > 1.1 else 'gradual'} tail development in later periods.

The most recent accident years require the highest reserves, as expected, with {reserves.idxmax()} showing the largest individual reserve of ${reserves.max():,.0f}. This analysis provides a robust foundation for setting appropriate claim reserves based on historical development patterns.
"""
    return explanation.strip()

def run_pipeline(data_path="data/claims.csv"):
    """
    Run the complete actuarial analysis pipeline
    
    Args:
        data_path: Path to the claims data file
    """
    print("\n" + "="*60)
    print("🚀 RISIAN - AGENTIC ACTUARIAL ANALYSIS")
    print("="*60)
    
    try:
        # Step 1: Data Loading and Inspection
        print("\n📊 STEP 1: DATA INSPECTION")
        print("-" * 30)
        print("🔍 Loading and inspecting data...")
        df = read_data(data_path)
        inspect_data(df)
        
        # Step 2: Data Cleaning
        print("\n🧹 STEP 2: DATA CLEANING")
        print("-" * 30)
        df_clean = clean_data(df)
        print("✅ Data cleaned successfully")
        
        # Step 3: LLM Model Selection
        print("\n🤖 STEP 3: AI MODEL SELECTION")
        print("-" * 30)
        summary = summarize_data(df_clean)
        model_decision = llm_decide_model(summary)
        print(f"✅ Selected Model: {model_decision['model']}")
        print(f"📝 Reasoning: {model_decision['reason']}")
        
        # Step 4: Triangle Construction and Analysis
        print("\n📐 STEP 4: ACTUARIAL MODELING")
        print("-" * 30)
        print("🔧 Building cumulative triangle...")
        cum = build_triangle(df_clean)
        print("📊 Computing development factors...")
        factors = compute_chainladder_factors(cum)
        print("🎯 Projecting ultimate claims...")
        ultimates = project_ultimates(cum, factors)
        print("💰 Calculating reserves...")
        reserves = compute_reserves(ultimates, cum)
        print("✅ Chain-Ladder analysis complete")
        
        # Step 5: Visualization
        print("\n📈 STEP 5: VISUALIZATION GENERATION")
        print("-" * 30)
        plot_all_charts(cum, factors, ultimates, reserves)
        
        # Step 6: LLM Explanation
        print("\n📝 STEP 6: AI-POWERED EXPLANATION")
        print("-" * 30)
        explanation = llm_explain_results(cum, factors, ultimates, reserves)
        
        # Save explanation
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        explanation_file = f"outputs/explanation_{timestamp}.txt"
        with open(explanation_file, 'w') as f:
            f.write(f"RISIAN ACTUARIAL ANALYSIS REPORT\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 50 + "\n\n")
            f.write(explanation)
            f.write(f"\n\n" + "=" * 50 + "\n")
            f.write("TECHNICAL DETAILS:\n")
            f.write(f"Development Factors: {factors}\n")
            f.write(f"Total Ultimate Claims: ${ultimates.sum():,.2f}\n")
            f.write(f"Total Reserves: ${reserves.sum():,.2f}\n")
            f.write(f"Reserve Ratio: {(reserves.sum()/ultimates.sum()*100):.2f}%\n")
        
        print(f"📄 Executive summary saved to {explanation_file}")
        
        # Step 7: Results Summary
        print("\n🎉 ANALYSIS COMPLETE!")
        print("=" * 60)
        print(f"📊 Total Reserve Required: ${reserves.sum():,.0f}")
        print(f"📈 Ultimate Claims: ${ultimates.sum():,.0f}")
        print(f"📋 Reports saved to outputs/ directory")
        print(f"🤖 AI-powered insights included")
        print("=" * 60)
        
        return {
            'triangle': cum,
            'factors': factors,
            'ultimates': ultimates,
            'reserves': reserves,
            'explanation': explanation,
            'total_reserves': reserves.sum()
        }
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        print("🔧 Please check your data file and try again")
        raise

if __name__ == "__main__":
    # Allow running directly or with command line argument
    import sys
    data_path = sys.argv[1] if len(sys.argv) > 1 else "data/claims.csv"
    run_pipeline(data_path)