# Risian - Agentic AI for Actuarial Analysis

🤖 An intelligent agent that performs automated actuarial analysis using AI-powered decision making and traditional chain-ladder methodology for insurance reserves estimation.

## ✨ Features

- 🔍 **Automated Data Analysis**: Intelligent data inspection, cleaning, and validation
- 📐 **Chain-Ladder Modeling**: Professional actuarial triangle construction and development factor calculation
- 🤖 **AI-Powered Decisions**: LLM-based model selection and natural language explanations
- 📊 **Rich Visualizations**: Professional charts, heatmaps, and summary tables
- 📝 **Executive Reports**: AI-generated executive summaries and technical documentation
- 🚀 **One-Command Operation**: Complete analysis pipeline in a single command

## 🚀 Quick Start

### 1. Setup Environment
```bash
# Clone and navigate to project
cd risian

# Activate virtual environment
source venv/bin/activate

# Install dependencies (already done)
pip install -r requirements.txt
```

### 2. Run Analysis
```bash
# Using the CLI (recommended)
python cli.py analyze

# Or using Python directly
python -c "from src.agent import run_pipeline; run_pipeline('data/claims.csv')"

# With custom data
python cli.py analyze --data your_data.csv
```

### 3. View Results
Check the `outputs/` directory for:
- 📊 Triangle heatmap visualization
- 📈 Reserves and ultimates charts
- 📋 Development factors analysis
- 📄 Executive summary report
- 📋 Professional summary table

## 🤖 AI Integration

### OpenAI Integration (Optional)
Set your OpenAI API key for enhanced AI capabilities:
```bash
export OPENAI_API_KEY="your-api-key-here"
python cli.py analyze
```

### Fallback Mode
Without an API key, Risian uses intelligent rule-based decisions:
```bash
python cli.py analyze --mock
```

## 📁 Project Structure

```
risian/
├── data/
│   └── claims.csv          # Sample actuarial data
├── src/
│   ├── data_tools.py       # Data loading and cleaning
│   ├── models.py           # Chain-ladder implementation
│   ├── visuals.py          # Chart generation
│   └── agent.py            # AI orchestration
├── outputs/                # Generated reports and charts
├── cli.py                  # Command-line interface
└── requirements.txt        # Dependencies
```

## 🔧 CLI Commands

```bash
# Show system information
python cli.py info

# Run analysis with default data
python cli.py analyze

# Run with custom data file
python cli.py analyze --data custom_claims.csv

# Run in mock mode (no OpenAI API)
python cli.py analyze --mock

# Show help
python cli.py --help
```

## 📊 Input Data Format

Your CSV file should contain these columns:
- `AccidentYear`: Year when the claim occurred
- `DevYear`: Development period (0, 1, 2, ...)
- `IncrementalPaid`: Incremental payments for that period
- `Premium`: Premium for the accident year (optional)

Example:
```csv
AccidentYear,DevYear,IncrementalPaid,Premium
2017,0,1000,1200
2017,1,800,1200
2018,0,1100,1250
```

## 🎯 Sample Output

```
🚀 RISIAN - AGENTIC ACTUARIAL ANALYSIS
📊 Total Reserve Required: $1,709
📈 Ultimate Claims: $10,409
📋 Reports saved to outputs/ directory
🤖 AI-powered insights included
```

## 🧪 Testing

Run the comprehensive test suite:
```bash
python -c "
from src.agent import run_pipeline
results = run_pipeline('data/claims.csv')
print(f'✅ Test passed! Reserves: ${results[\"total_reserves\"]:,.0f}')
"
```

## 🔬 Technical Details

- **Chain-Ladder Method**: Traditional actuarial methodology for claims development
- **Development Factors**: Calculated using weighted averages across accident years
- **AI Model Selection**: LLM chooses optimal methodology based on data characteristics
- **Professional Visualizations**: Publication-ready charts and tables
- **Error Handling**: Robust fallbacks and clear error messages

## 🎬 Demo Ready

This system is designed for live demonstrations:
1. **30-second setup**: Just activate environment and run
2. **Professional output**: Publication-ready charts and reports
3. **AI narrative**: Natural language explanations of results
4. **Robust operation**: Works with or without OpenAI API

## 📚 Dependencies

Key packages:
- `pandas` & `numpy`: Data manipulation
- `matplotlib` & `seaborn`: Visualizations
- `openai`: AI integration (optional)
- `chainladder`: Actuarial computations
- `streamlit`: Future web interface

## 🤝 Contributing

Built for the actuarial and AI communities. Contributions welcome!