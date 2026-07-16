# 📥 Installation Guide

**Complete setup instructions for the Trading Security System**

## 🎯 Prerequisites

### System Requirements
- **Operating System**: Windows 10/11, macOS 10.15+, or Linux (Ubuntu 18.04+)
- **Python**: Version 3.8 or higher
- **Memory**: Minimum 4GB RAM (8GB recommended)
- **Storage**: At least 500MB free space
- **Network**: Internet connection for package installation

### Required Software
- **Python 3.8+**: [Download from python.org](https://www.python.org/downloads/)
- **Git**: [Download from git-scm.com](https://git-scm.com/downloads)
- **Code Editor**: VS Code, PyCharm, or any text editor

## 🚀 Installation Steps

### Step 1: Clone the Repository

```bash
# Clone the repository
git clone <repository-url>
cd trading-security-system

# Verify the structure
ls -la
```

### Step 2: Set Up Python Environment

#### Option A: Using Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Verify activation
which python  # Should show path to venv
```

#### Option B: Using Conda

```bash
# Create conda environment
conda create -n trading-security python=3.9
conda activate trading-security
```

### Step 3: Install Dependencies

```bash
# Install main requirements
pip install -r requirements.txt

# Install additional dependencies for AI model
pip install -r "Ai Model/bot_detection_model/requirements.txt"

# Verify installations
python -c "import flask, joblib, numpy; print('All packages installed successfully!')"
```

### Step 4: Verify File Structure

Ensure the following files and directories exist:

```
trading-security-system/
├── app.py                              # Main application
├── detect_bot.py                       # Bot detection interface
├── requirements.txt                    # Main dependencies
├── data/
│   └── events.json                    # Sample data
├── templates/
│   └── Dashboard.html                 # Web interface
├── Ai Model/
│   ├── bot_detection_model/
│   │   ├── bot_detection_model.pkl    # Trained model
│   │   └── requirements.txt           # Model dependencies
│   └── feature/
│       └── feature_info.json          # Feature definitions
└── docs/                              # Documentation
```

### Step 5: Test the Installation

```bash
# Test the bot detection module
python detect_bot.py

# Expected output: Model loading and example prediction
```

## 🔧 Configuration

### Environment Variables (Optional)

Create a `.env` file in the root directory:

```bash
# .env file
FLASK_ENV=development
FLASK_DEBUG=True
LOG_LEVEL=INFO
MAX_EVENT_AGE_HOURS=1
```

### Model Path Configuration

The system automatically detects model files, but you can specify custom paths:

```python
# In app.py, modify these lines if needed:
MODEL_PATH = Path("path/to/your/bot_detection_model.pkl")
FEATURE_INFO_PATH = Path("path/to/your/feature_info.json")
```

## 🚀 First Run

### 1. Start the Application

```bash
# Make sure virtual environment is activated
python app.py
```

### 2. Access the Dashboard

- Open your web browser
- Navigate to: `http://localhost:5000`
- You should see the Trading Security Dashboard

### 3. Verify Functionality

- Check that the dashboard loads without errors
- Verify that sample data is being analyzed
- Confirm that the 5-second auto-refresh is working

## 📊 Sample Data Setup

### Using Provided Sample Data

The system includes sample trading events in `data/events.json`:

```json
[
  {
    "timestamp": "2025-08-11T11:55:00.123Z",
    "action": "buy",
    "price": 100.50,
    "quantity": 100,
    "account_id": "ACC001"
  }
]
```

### Adding Your Own Data

1. **Replace the sample file**: Overwrite `data/events.json` with your data
2. **Format requirements**: Ensure JSON format with required fields
3. **Timestamp format**: Use ISO 8601 format (YYYY-MM-DDTHH:MM:SS.sssZ)

## 🧪 Testing the Installation

### Automated Tests

```bash
# Run basic functionality tests
python -c "
import sys
sys.path.append('.')
from app import app, security_system
print('✅ Flask app loaded successfully')
print('✅ Security system initialized')
print('✅ Model loaded:', security_system.model is not None)
"
```

### Manual Testing

1. **Dashboard Access**: Verify `http://localhost:5000` loads
2. **Auto-Analysis**: Check that data is analyzed every 5 seconds
3. **File Upload**: Test manual JSON file upload functionality
4. **Time Filtering**: Verify different time range selections work

## 🚨 Troubleshooting

### Common Issues

#### 1. **Module Not Found Errors**

```bash
# Solution: Ensure virtual environment is activated
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux
```

#### 2. **Model File Not Found**

```bash
# Check if model files exist
ls -la "Ai Model/bot_detection_model/"
ls -la "Ai Model/feature/"

# Verify file permissions
chmod 644 "Ai Model/bot_detection_model/bot_detection_model.pkl"
```

#### 3. **Port Already in Use**

```bash
# Find process using port 5000
netstat -ano | findstr :5000  # Windows
lsof -i :5000                  # macOS/Linux

# Kill the process or change port in app.py
```

#### 4. **Permission Denied**

```bash
# On Linux/macOS, ensure proper permissions
chmod +x app.py
chmod 755 data/
```

### Getting Help

If you encounter issues:

1. **Check the logs**: Review `trading_security_audit.log`
2. **Verify dependencies**: Ensure all packages are installed
3. **Check file paths**: Confirm model files are in correct locations
4. **Review error messages**: Look for specific error details

## 🔄 Updates and Maintenance

### Updating Dependencies

```bash
# Update all packages
pip install --upgrade -r requirements.txt
pip install --upgrade -r "Ai Model/bot_detection_model/requirements.txt"
```

### Updating the Model

1. **Backup current model**: Copy existing `.pkl` file
2. **Replace model file**: Update `bot_detection_model.pkl`
3. **Update features**: Modify `feature_info.json` if needed
4. **Restart application**: Reload the Flask app

## 📚 Next Steps

After successful installation:

1. **Read the [API Reference](API_REFERENCE.md)** to understand the endpoints
2. **Review [Feature Engineering](FEATURE_ENGINEERING.md)** for technical details
3. **Check [Deployment Guide](DEPLOYMENT.md)** for production setup
4. **Explore the dashboard** to understand the interface

## ✅ Installation Checklist

- [ ] Repository cloned successfully
- [ ] Python environment created and activated
- [ ] All dependencies installed
- [ ] File structure verified
- [ ] Model files accessible
- [ ] Application starts without errors
- [ ] Dashboard accessible at localhost:5000
- [ ] Sample data analyzed successfully
- [ ] Auto-refresh working (5-second intervals)

---

**🎉 Congratulations! Your Trading Security System is now installed and ready to use.** 