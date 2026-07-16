# 🚀 Trading Security System

**Advanced AI-Powered Bot Detection & Regulatory Compliance Platform**

A comprehensive trading security system that automatically detects algorithmic trading bots and ensures regulatory compliance with SEC, FINRA, and MiFID II requirements.

## 🌟 Features

- **🤖 AI-Powered Bot Detection**: Machine learning model trained to identify human vs. bot trading patterns
- **📊 Real-time Analysis**: Continuous monitoring with 5-second auto-refresh
- **🔍 Automated Feature Extraction**: Automatically calculates trading behavior features from raw event data
- **📈 Interactive Dashboard**: Modern, responsive web interface with real-time updates
- **⚡ Data Freshness Filtering**: Configurable time ranges (1 hour to 24 hours or all data)
- **📋 Compliance Recommendations**: Automated regulatory compliance suggestions
- **🆔 Account Flagging**: Identifies and tracks suspicious trading accounts
- **📝 Comprehensive Logging**: Full audit trail for regulatory compliance

## 🏗️ System Architecture

```
Trading Security System
├── 🧠 AI Model Layer
│   ├── bot_detection_model.pkl (Trained ML model)
│   ├── feature_info.json (Feature metadata)
│   └── detect_bot.py (Model interface)
├── 🌐 Web Application Layer
│   ├── app.py (Flask backend)
│   ├── templates/Dashboard.html (Frontend)
│   └── data/events.json (Trading events)
└── 📊 Analysis Layer
    ├── Feature extraction
    ├── Real-time monitoring
    └── Compliance reporting
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Required packages (see [Installation Guide](docs/INSTALLATION.md))

### 1. Clone Repository
```bash
git clone <repository-url>
cd trading-security-system
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Start the System
```bash
python app.py
```

### 4. Access Dashboard
Open your browser and navigate to: `http://localhost:5000`

## 📁 Project Structure

```
├── README.md                           # This file - Project overview
├── docs/                              # Documentation directory
│   ├── INSTALLATION.md                # Installation guide
│   ├── API_REFERENCE.md               # API endpoints documentation
│   ├── FEATURE_ENGINEERING.md         # Feature extraction details
│   ├── DEPLOYMENT.md                  # Deployment instructions
│   └── TROUBLESHOOTING.md             # Common issues and solutions
├── app.py                             # Main Flask application
├── detect_bot.py                      # Bot detection model interface
├── requirements.txt                   # Python dependencies
├── data/                              # Data directory
│   ├── events.json                    # Sample trading events
│   └── test_requirements.txt          # Testing dependencies
├── templates/                         # Frontend templates
│   └── Dashboard.html                 # Main dashboard interface
├── Ai Model/                          # AI model files
│   ├── bot_detection_model/           # Model artifacts
│   │   ├── bot_detection_model.pkl    # Trained model
│   │   ├── requirements.txt           # Model dependencies
│   │   └── *.png                      # Model performance visualizations
│   └── feature/                       # Feature definitions
│       └── feature_info.json          # Feature metadata
└── trading_security_audit.log         # System audit log
```

## 🔧 Core Components

### 1. **AI Model** (`detect_bot.py`)
- Pre-trained machine learning model for bot detection
- Supports multiple classification types: human, moderate_bot, advanced_bot
- Feature importance analysis and confidence scoring

### 2. **Web Application** (`app.py`)
- Flask-based REST API
- Automated feature extraction from trading events
- Real-time analysis and monitoring
- Configurable data freshness filtering

### 3. **Dashboard Interface** (`templates/Dashboard.html`)
- Modern, responsive web interface
- Real-time updates every 5 seconds
- Interactive risk indicators and probability bars
- Scrollable flagged accounts display

### 4. **Feature Engineering**
- **max_time_diff**: Maximum time difference between events
- **std_time_diff**: Standard deviation of time differences
- **num_time_events**: Total number of trading events
- **num_behavior_movements**: Unique trading actions
- **events_per_sec**: Trading frequency
- **total_duration**: Total trading session duration
- **avg_time_diff**: Average time between events

## 📊 Supported Data Formats

### Input Format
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

### Output Format
```json
{
  "status": "success",
  "classification": "human",
  "confidence": 0.95,
  "probabilities": {
    "human": 0.95,
    "moderate_bot": 0.03,
    "advanced_bot": 0.02
  },
  "account_ids": ["ACC001", "ACC002"],
  "recommendations": ["Continue routine monitoring"]
}
```

## 🎯 Use Cases

- **Financial Institutions**: Monitor trading activities for regulatory compliance
- **Trading Platforms**: Detect and prevent algorithmic trading abuse
- **Compliance Officers**: Automated SEC, FINRA, and MiFID II compliance
- **Risk Management**: Real-time identification of suspicious trading patterns
- **Audit & Reporting**: Comprehensive logging for regulatory audits

## 🔒 Compliance Standards

- **SEC Rule 15c3-5**: Market access controls
- **FINRA Rule 3110**: Supervision and compliance
- **MiFID II**: Markets in Financial Instruments Directive

## 📚 Documentation

- **[Installation Guide](docs/INSTALLATION.md)**: Step-by-step setup instructions
- **[API Reference](docs/API_REFERENCE.md)**: Complete API documentation
- **[Feature Engineering](docs/FEATURE_ENGINEERING.md)**: Technical details about feature extraction
- **[Deployment Guide](docs/DEPLOYMENT.md)**: Production deployment instructions
- **[Troubleshooting](docs/TROUBLESHOOTING.md)**: Common issues and solutions

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Documentation**: Check the [docs/](docs/) directory
- **Issues**: Report bugs via GitHub Issues
- **Questions**: Open a GitHub Discussion

## 🔄 Version History

- **v1.0.0**: Initial release with core bot detection functionality
- **v1.1.0**: Added automated feature extraction and real-time monitoring
- **v1.2.0**: Enhanced dashboard with configurable time filtering
- **v1.3.0**: Improved UI/UX and scrollable content areas

---

**Built with ❤️ for secure and compliant trading environments** 