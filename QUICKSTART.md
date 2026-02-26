# 🚀 Quick Start Guide

Get Bharat-Grid AI running in 3 minutes!

## Step 1: Install (30 seconds)

```bash
pip install -r requirements.txt
```

## Step 2: Test (10 seconds)

```bash
python test_system.py
```

You should see:
```
✓ All tests passed! System is ready to run.
```

## Step 3: Run (Choose one)

### Option A: Console Mode (Simple)
```bash
python run_console.py
```

Watch the energy distribution decisions in your terminal. Press `Ctrl+C` to stop.

### Option B: Dashboard Mode (Visual)
```bash
streamlit run run_dashboard.py
```

Your browser will open automatically with a live dashboard showing:
- 📊 Real-time supply/demand graph
- ⚡ Node status (connected/disconnected)
- 🚨 Emergency alerts
- 🤖 AI explanations

## What You'll See

The system simulates a rural micro-grid with:
- **2 Solar panels** generating power (varies with weather)
- **1 Hospital** (critical priority - always gets power first)
- **2 Water pumps** (medium priority)
- **3 Homes** (low priority - disconnected first during shortages)

Every second, the system:
1. Generates new data (supply/demand changes)
2. Computes optimal distribution
3. Explains the decision with AI

## Understanding the Output

### Normal Operation
```
Supply: 50 kW | Demand: 45 kW
✓ All nodes connected
```

### Shortage Scenario
```
Supply: 40 kW | Demand: 55 kW
✓ Hospital: Full power
✓ Pumps: Full power
✗ Homes: Disconnected (shortage)
```

### Emergency Mode
```
Supply: 20 kW | Demand: 60 kW (Hospital needs 25 kW)
🚨 EMERGENCY MODE
✓ Hospital: All available power
✗ Everything else: Disconnected
```

## Troubleshooting

### Import Errors
```bash
# Make sure you're in the project directory
cd bharat-grid-ai

# Reinstall dependencies
pip install -r requirements.txt --upgrade
```

### Dashboard Won't Open
```bash
# Try specifying the port
streamlit run run_dashboard.py --server.port 8501
```

### "Rules file not found"
```bash
# Make sure rules.txt exists in the current directory
ls rules.txt
```

## Next Steps

- 📖 Read [README.md](README.md) for detailed documentation
- 📊 Read [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) for architecture details
- 🔧 Modify `rules.txt` to change distribution rules
- 🎨 Customize `dashboard.py` to change visualizations
- 🧪 Add tests in `test_system.py`

## Tips

- **Console mode** is great for quick testing and debugging
- **Dashboard mode** is perfect for demos and presentations
- Press `Ctrl+C` to stop the simulation anytime
- The system runs indefinitely - let it run to see different scenarios
- Weather changes randomly (70% sunny, 30% cloudy)
- Emergency mode activates when hospital demand > total supply

## Questions?

Check the code comments - every function is documented!

---

**Enjoy exploring Bharat-Grid AI! 🌞⚡**
