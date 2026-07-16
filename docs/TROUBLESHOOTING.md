# 🚨 Troubleshooting Guide

**Common issues and solutions for the Trading Security System**

## 🔍 Quick Diagnostic Checklist

Before diving into specific issues, run through this checklist:

- [ ] **Python version**: `python --version` (should be 3.8+)
- [ ] **Dependencies installed**: `pip list | grep -E "(flask|joblib|numpy)"`
- [ ] **Model files exist**: Check `Ai Model/bot_detection_model/` and `Ai Model/feature/`
- [ ] **Port availability**: `netstat -an | grep :5000` (should be free)
- [ ] **File permissions**: Ensure read access to model files
- [ ] **Log files**: Check `trading_security_audit.log` for errors

## 🚨 Common Issues & Solutions

### 1. **Model Loading Errors**

#### Issue: `FileNotFoundError: Critical security component missing`

**Symptoms:**
```
FileNotFoundError: Critical security component missing
```

**Causes:**
- Model file not found in expected locations
- Incorrect file paths
- Missing model files

**Solutions:**

**Option A: Verify File Structure**
```bash
# Check if model files exist
ls -la "Ai Model/bot_detection_model/"
ls -la "Ai Model/feature/"

# Expected files:
# - Ai Model/bot_detection_model/bot_detection_model.pkl
# - Ai Model/feature/feature_info.json
```

**Option B: Manual Path Specification**
```python
# In app.py, temporarily hardcode paths for testing
MODEL_PATH = Path("Ai Model/bot_detection_model/bot_detection_model.pkl")
FEATURE_INFO_PATH = Path("Ai Model/feature/feature_info.json")
```

**Option C: Copy Files to Root Directory**
```bash
# Copy model files to project root for testing
cp "Ai Model/bot_detection_model/bot_detection_model.pkl" .
cp "Ai Model/feature/feature_info.json" .
```

**Option D: Check File Permissions**
```bash
# On Linux/macOS
chmod 644 "Ai Model/bot_detection_model/bot_detection_model.pkl"
chmod 644 "Ai Model/feature/feature_info.json"

# On Windows (PowerShell)
icacls "Ai Model\bot_detection_model\bot_detection_model.pkl" /grant Everyone:F
icacls "Ai Model\feature\feature_info.json" /grant Everyone:F
```

#### Issue: `ModuleNotFoundError: No module named 'joblib'`

**Symptoms:**
```
ModuleNotFoundError: No module named 'joblib'
```

**Solutions:**
```bash
# Install missing dependencies
pip install joblib numpy scikit-learn

# Or install all requirements
pip install -r requirements.txt
pip install -r "Ai Model/bot_detection_model/requirements.txt"
```

### 2. **Flask Application Errors**

#### Issue: `Address already in use`

**Symptoms:**
```
OSError: [Errno 98] Address already in use
```

**Solutions:**

**Option A: Kill Existing Process**
```bash
# Find process using port 5000
lsof -i :5000  # macOS/Linux
netstat -ano | findstr :5000  # Windows

# Kill the process
kill -9 <PID>  # macOS/Linux
taskkill /PID <PID> /F  # Windows
```

**Option B: Change Port**
```python
# In app.py, change the port
if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5001, debug=True)  # Changed to 5001
```

**Option C: Use Different Host**
```python
# In app.py, use localhost only
if __name__ == "__main__":
    app.run(host='127.0.0.1', port=5000, debug=True)
```

#### Issue: `Template not found`

**Symptoms:**
```
jinja2.exceptions.TemplateNotFound: Dashboard.html
```

**Solutions:**

**Option A: Verify Template Location**
```bash
# Check if template exists
ls -la templates/
# Should show: templates/Dashboard.html
```

**Option B: Check Template Path**
```python
# In app.py, verify template directory
app = Flask(__name__, template_folder='templates')
```

**Option C: Create Missing Template**
```bash
# If templates directory is missing
mkdir templates
# Copy Dashboard.html to templates/
```

### 3. **Data Processing Errors**

#### Issue: `No recent events found`

**Symptoms:**
```
ValueError: No recent events found (all events are older than 1 hour)
```

**Solutions:**

**Option A: Update Event Timestamps**
```json
// In data/events.json, ensure timestamps are current
[
  {
    "timestamp": "2025-08-11T12:00:00.000Z",  // Current time
    "action": "buy",
    "price": 100.50,
    "quantity": 100,
    "account_id": "ACC001"
  }
]
```

**Option B: Adjust Time Filter**
```python
# In app.py, increase the time window
MAX_EVENT_AGE_HOURS = 24  # Changed from 1 to 24
```

**Option C: Disable Time Filtering**
```python
# In app.py, comment out time filtering
# recent_events = _filter_recent_events(events, max_age_hours=MAX_EVENT_AGE_HOURS)
recent_events = events  # Use all events
```

#### Issue: `Invalid timestamp format`

**Symptoms:**
```
ValueError: Invalid timestamp format: [timestamp]
```

**Solutions:**

**Option A: Fix Timestamp Format**
```json
// Use ISO 8601 format
{
  "timestamp": "2025-08-11T12:00:00.000Z",  // Correct format
  // ... other fields
}
```

**Option B: Update Timestamp Parser**
```python
# In app.py, add more timestamp formats
def _parse_timestamp_to_epoch_seconds(ts):
    # Add your specific format here
    if isinstance(ts, str):
        try:
            # Try your specific format
            dt = datetime.strptime(ts, "%Y-%m-%d %H:%M:%S")
            return dt.replace(tzinfo=timezone.utc).timestamp()
        except:
            # Fall back to existing logic
            pass
```

### 4. **Dashboard Display Issues**

#### Issue: **"Error connecting to server for file analysis"**

**Symptoms:**
- Dashboard shows connection error
- No analysis results displayed
- Red error banner visible

**Solutions:**

**Option A: Check Server Status**
```bash
# Verify Flask app is running
ps aux | grep python  # macOS/Linux
tasklist | findstr python  # Windows

# Check if port is listening
netstat -an | grep :5000
```

**Option B: Verify Events File**
```bash
# Check if events file exists and has content
ls -la data/events.json
cat data/events.json | head -5  # Show first 5 lines
```

**Option C: Check Browser Console**
```javascript
// Open browser developer tools (F12)
// Check Console tab for JavaScript errors
// Check Network tab for failed requests
```

#### Issue: **Probability bars not visible**

**Symptoms:**
- Percentage values shown but bars appear empty
- No visual progress bars displayed

**Solutions:**

**Option A: Check CSS Loading**
```html
<!-- In Dashboard.html, verify CSS is loaded -->
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
```

**Option B: Verify JavaScript Execution**
```javascript
// In browser console, check if displayResults function is called
console.log('Probability bars:', document.getElementById('probability-bars').innerHTML);
```

**Option C: Force CSS Updates**
```css
/* In Dashboard.html, add explicit styling */
.probability-bar {
    height: 12px !important;
    background: rgba(255, 255, 255, 0.1) !important;
    border-radius: 6px !important;
}

.probability-bar .progress-bar {
    height: 100% !important;
    min-width: 20px !important;
}
```

### 5. **Performance Issues**

#### Issue: **Slow response times**

**Symptoms:**
- Dashboard takes >5 seconds to load
- Analysis requests timeout
- High CPU/memory usage

**Solutions:**

**Option A: Optimize Model Loading**
```python
# In app.py, add model caching
_model_cache = None

def get_model():
    global _model_cache
    if _model_cache is None:
        _model_cache = joblib.load(MODEL_PATH)
    return _model_cache
```

**Option B: Reduce Auto-refresh Frequency**
```javascript
// In Dashboard.html, increase refresh interval
setInterval(pollFileAnalysis, 10000);  // Changed from 5000 to 10000ms
```

**Option C: Optimize Feature Extraction**
```python
# In app.py, cache feature calculations
from functools import lru_cache

@lru_cache(maxsize=128)
def cached_extract_features(events_hash):
    # Use hash of events for caching
    pass
```

#### Issue: **High memory usage**

**Symptoms:**
- Application consumes excessive RAM
- System becomes unresponsive
- Memory leaks over time

**Solutions:**

**Option A: Limit Event Processing**
```python
# In app.py, limit events processed
MAX_EVENTS_PER_ANALYSIS = 1000

def extract_features_from_events(events):
    if len(events) > MAX_EVENTS_PER_ANALYSIS:
        events = events[-MAX_EVENTS_PER_ANALYSIS:]  # Use most recent
```

**Option B: Garbage Collection**
```python
# In app.py, add explicit garbage collection
import gc

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        # ... existing code ...
        return jsonify(response)
    finally:
        gc.collect()  # Force garbage collection
```

### 6. **Network & Connectivity Issues**

#### Issue: **Cannot access dashboard from other devices**

**Symptoms:**
- Dashboard works on localhost but not from other machines
- Network timeout errors
- Connection refused

**Solutions:**

**Option A: Check Firewall Settings**
```bash
# On Linux
sudo ufw allow 5000

# On Windows
netsh advfirewall firewall add rule name="Trading Security" dir=in action=allow protocol=TCP localport=5000
```

**Option B: Verify Host Binding**
```python
# In app.py, ensure binding to all interfaces
if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=False)  # Changed from localhost
```

**Option C: Check Network Configuration**
```bash
# Verify network interface
ip addr show  # Linux
ipconfig      # Windows

# Test connectivity
ping <your-ip-address>
```

## 🔧 Advanced Troubleshooting

### 1. **Debug Mode Activation**

Enable detailed logging for troubleshooting:

```python
# In app.py, enable debug mode
import logging
logging.basicConfig(level=logging.DEBUG)

# Add debug endpoints
@app.route('/debug/model')
def debug_model():
    return jsonify({
        "model_loaded": security_system.model is not None,
        "feature_names": security_system.feature_names,
        "model_path": str(MODEL_PATH),
        "feature_info_path": str(FEATURE_INFO_PATH)
    })

@app.route('/debug/events')
def debug_events():
    try:
        events = _load_events_from_file(EVENTS_FILE_PATH)
        return jsonify({
            "total_events": len(events),
            "sample_events": events[:3],
            "file_path": str(EVENTS_FILE_PATH)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500
```

### 2. **System Health Check**

Create a comprehensive health check:

```python
@app.route('/health/detailed')
def detailed_health_check():
    """Comprehensive system health check."""
    health_status = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "checks": {}
    }
    
    # Check model
    try:
        if security_system.model is None:
            health_status["checks"]["model"] = {"status": "failed", "error": "Model not loaded"}
            health_status["status"] = "unhealthy"
        else:
            health_status["checks"]["model"] = {"status": "healthy"}
    except Exception as e:
        health_status["checks"]["model"] = {"status": "failed", "error": str(e)}
        health_status["status"] = "unhealthy"
    
    # Check events file
    try:
        if EVENTS_FILE_PATH.exists():
            events = _load_events_from_file(EVENTS_FILE_PATH)
            health_status["checks"]["events"] = {
                "status": "healthy",
                "count": len(events)
            }
        else:
            health_status["checks"]["events"] = {"status": "failed", "error": "File not found"}
            health_status["status"] = "unhealthy"
    except Exception as e:
        health_status["checks"]["events"] = {"status": "failed", "error": str(e)}
        health_status["status"] = "unhealthy"
    
    # Check file permissions
    try:
        model_readable = os.access(MODEL_PATH, os.R_OK)
        health_status["checks"]["permissions"] = {
            "status": "healthy" if model_readable else "failed",
            "model_readable": model_readable
        }
    except Exception as e:
        health_status["checks"]["permissions"] = {"status": "failed", "error": str(e)}
    
    return jsonify(health_status)
```

### 3. **Performance Profiling**

Add performance monitoring:

```python
import time
import cProfile
import pstats

def profile_function(func):
    """Decorator to profile function performance."""
    def wrapper(*args, **kwargs):
        profiler = cProfile.Profile()
        profiler.enable()
        
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        
        profiler.disable()
        
        # Log performance metrics
        logger.info(f"Function {func.__name__} took {end_time - start_time:.4f} seconds")
        
        # Save profile stats
        stats = pstats.Stats(profiler)
        stats.sort_stats('cumulative')
        stats.dump_stats(f'profile_{func.__name__}.prof')
        
        return result
    return wrapper

# Use the decorator
@app.route('/analyze', methods=['POST'])
@profile_function
def analyze():
    # ... existing code ...
```

## 📋 Troubleshooting Checklist

### Before Reporting Issues

- [ ] **Restarted the application** after making changes
- [ ] **Cleared browser cache** and cookies
- [ ] **Checked log files** for error messages
- [ ] **Verified file permissions** and paths
- [ ] **Tested with minimal data** to isolate issues
- [ ] **Checked system resources** (CPU, memory, disk)

### Information to Include

When reporting issues, include:

1. **Error messages** (exact text)
2. **System information** (OS, Python version, dependencies)
3. **Steps to reproduce** the issue
4. **Log file contents** (relevant sections)
5. **Sample data** that causes the issue
6. **Expected vs. actual behavior**

### Common Workarounds

- **Model loading issues**: Copy model files to project root
- **Port conflicts**: Change port number in app.py
- **Permission errors**: Run as administrator/sudo
- **Template issues**: Verify file paths and encoding
- **Performance problems**: Reduce data size or refresh frequency

## 🆘 Getting Help

### 1. **Check Documentation**
- Review this troubleshooting guide
- Check the [Installation Guide](INSTALLATION.md)
- Review [API Reference](API_REFERENCE.md)

### 2. **Review Logs**
```bash
# Check application logs
tail -f trading_security_audit.log

# Check system logs
tail -f /var/log/syslog  # Linux
tail -f /var/log/system.log  # macOS
```

### 3. **Community Support**
- GitHub Issues: Report bugs and request features
- GitHub Discussions: Ask questions and share solutions
- Documentation: Suggest improvements

### 4. **Professional Support**
For enterprise users:
- Contact support team
- Request custom solutions
- Schedule training sessions

---

**🔧 This troubleshooting guide covers the most common issues. If your problem persists, check the logs and provide detailed information for faster resolution.** 