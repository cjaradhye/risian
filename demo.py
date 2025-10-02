#!/usr/bin/env python3
"""
Risian Demo Script - Showcases key features for presentations
"""
import time
import os
from src.agent import run_pipeline

def demo_banner():
    """Display demo banner"""
    print("\n" + "🎬" * 20)
    print("   RISIAN LIVE DEMO")
    print("   Agentic AI for Actuarial Analysis")
    print("🎬" * 20 + "\n")

def demo_pause(seconds=2):
    """Pause for dramatic effect"""
    time.sleep(seconds)

def main():
    demo_banner()
    
    print("🎯 DEMO SCENARIO:")
    print("   Insurance company needs to estimate claim reserves")
    print("   for their liability portfolio using AI-powered analysis")
    demo_pause()
    
    print("\n📊 SAMPLE DATA:")
    print("   • 4 accident years (2017-2020)")
    print("   • Claims development over 4 periods") 
    print("   • Traditional actuarial triangle structure")
    demo_pause()
    
    print("\n🚀 STARTING AI ANALYSIS...")
    print("   The agent will:")
    print("   1. 🔍 Inspect and clean the data")
    print("   2. 🤖 Use AI to select optimal model")
    print("   3. 📐 Build claims development triangle")
    print("   4. 🎯 Calculate reserves using Chain-Ladder")
    print("   5. 📊 Generate professional visualizations") 
    print("   6. 📝 Create AI-powered executive summary")
    demo_pause(3)
    
    # Run the actual analysis
    results = run_pipeline("data/claims.csv")
    
    print("\n🎉 DEMO COMPLETE!")
    print("=" * 50)
    print(f"📊 KEY RESULTS:")
    print(f"   Total Reserves: ${results['total_reserves']:,.0f}")
    print(f"   Ultimate Claims: ${results['ultimates'].sum():,.0f}")
    print(f"   Reserve Ratio: {(results['total_reserves']/results['ultimates'].sum()*100):.1f}%")
    
    print(f"\n📁 GENERATED FILES:")
    output_files = [
        "Triangle heatmap visualization",
        "Reserves and ultimates chart", 
        "Development factors analysis",
        "Professional summary table",
        "AI-generated executive report"
    ]
    for i, file_desc in enumerate(output_files, 1):
        print(f"   {i}. {file_desc}")
    
    print(f"\n🤖 AI CAPABILITIES DEMONSTRATED:")
    ai_features = [
        "Intelligent model selection",
        "Natural language explanations", 
        "Professional report generation",
        "Fallback to rule-based decisions",
        "End-to-end automation"
    ]
    for feature in ai_features:
        print(f"   ✅ {feature}")
    
    print("\n🎬 END OF DEMO")
    print("   Ready for production use!")
    print("=" * 50)

if __name__ == "__main__":
    main()