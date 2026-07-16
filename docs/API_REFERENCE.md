# 🔌 API Reference

**Complete API documentation for the Trading Security System**

## 🌐 Base URL

```
http://localhost:5000
```

## 📋 API Endpoints

### 1. **Dashboard Interface**

#### `GET /`
**Description**: Main dashboard interface  
**Purpose**: Serves the web-based trading security dashboard  
**Response**: HTML page with interactive dashboard

**Example Request:**
```bash
curl http://localhost:5000/
```

**Response**: HTML dashboard page

---

### 2. **File Analysis**

#### `GET /analyze-file`
**Description**: Analyze trading events from the server-side events file  
**Purpose**: Automated analysis of trading data stored in `data/events.json`  
**Parameters**: 
- `time_range` (optional): Integer specifying hours to look back (default: 1)

**Query Parameters:**
| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `time_range` | integer | No | 1 | Hours to look back (0 = all data) |

**Example Requests:**
```bash
# Analyze last hour (default)
curl http://localhost:5000/analyze-file

# Analyze last 6 hours
curl http://localhost:5000/analyze-file?time_range=6

# Analyze all data (no time filter)
curl http://localhost:5000/analyze-file?time_range=0
```

**Response Format:**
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
  "feature_values": {
    "max_time_diff": 5.456,
    "std_time_diff": 2.123,
    "num_time_events": 20,
    "num_behavior_movements": 2,
    "events_per_sec": 0.5,
    "total_duration": 40.0,
    "avg_time_diff": 2.105
  },
  "assessment_time": "2025-08-11 11:57:00 UTC",
  "recommendations": [
    "Continue routine monitoring",
    "Schedule log analysis for quarterly SEC review",
    "No immediate action required"
  ],
  "account_ids": ["ACC001", "ACC002", "ACC003"]
}
```

**Error Responses:**
```json
{
  "status": "error",
  "message": "No recent events found (all events are older than 1 hour)"
}
```

---

### 3. **Manual Analysis**

#### `POST /analyze`
**Description**: Analyze custom trading events data  
**Purpose**: Manual analysis of trading events provided in request body  
**Content-Type**: `application/json`

**Request Body:**
```json
{
  "events": [
    {
      "timestamp": "2025-08-11T11:55:00.123Z",
      "action": "buy",
      "price": 100.50,
      "quantity": 100,
      "account_id": "ACC001"
    },
    {
      "timestamp": "2025-08-11T11:55:05.456Z",
      "action": "sell",
      "price": 100.75,
      "quantity": 50,
      "account_id": "ACC001"
    }
  ]
}
```

**Example Request:**
```bash
curl -X POST http://localhost:5000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "events": [
      {
        "timestamp": "2025-08-11T11:55:00.123Z",
        "action": "buy",
        "price": 100.50,
        "quantity": 100,
        "account_id": "ACC001"
      }
    ]
  }'
```

**Response Format**: Same as `/analyze-file` endpoint

**Error Responses:**
```json
{
  "status": "error",
  "message": "Request must be JSON with a key 'events' (array)."
}
```

```json
{
  "status": "error",
  "message": "Missing 'events' in request JSON."
}
```

```json
{
  "status": "error",
  "message": "At least two events are required to compute time-based features."
}
```

---

## 📊 Data Models

### Trading Event Structure

```json
{
  "timestamp": "string (ISO 8601)",
  "action": "string (buy/sell)",
  "price": "number",
  "quantity": "number",
  "account_id": "string"
}
```

**Field Descriptions:**
- **`timestamp`**: ISO 8601 formatted timestamp (e.g., "2025-08-11T11:55:00.123Z")
- **`action`**: Trading action type (typically "buy" or "sell")
- **`price`**: Price per unit (numeric)
- **`quantity`**: Number of units traded (numeric)
- **`account_id`**: Unique identifier for the trading account (string)

### Analysis Response Structure

```json
{
  "status": "success|error",
  "classification": "human|moderate_bot|advanced_bot",
  "confidence": "number (0.0-1.0)",
  "probabilities": {
    "human": "number (0.0-1.0)",
    "moderate_bot": "number (0.0-1.0)",
    "advanced_bot": "number (0.0-1.0)"
  },
  "feature_values": {
    "max_time_diff": "number",
    "std_time_diff": "number",
    "num_time_events": "number",
    "num_behavior_movements": "number",
    "events_per_sec": "number",
    "total_duration": "number",
    "avg_time_diff": "number"
  },
  "assessment_time": "string (UTC timestamp)",
  "recommendations": ["array of strings"],
  "account_ids": ["array of strings"]
}
```

---

## 🔍 Feature Engineering

### Extracted Features

The system automatically extracts the following features from trading events:

| Feature | Description | Calculation |
|---------|-------------|-------------|
| `max_time_diff` | Maximum time between consecutive events | `max(t2 - t1, t3 - t2, ...)` |
| `std_time_diff` | Standard deviation of time differences | Statistical standard deviation |
| `num_time_events` | Total number of trading events | `count(events)` |
| `num_behavior_movements` | Unique trading actions | `count(unique(actions))` |
| `events_per_sec` | Trading frequency | `num_events / total_duration` |
| `total_duration` | Total session duration | `last_timestamp - first_timestamp` |
| `avg_time_diff` | Average time between events | `mean(time_differences)` |

### Feature Importance

Based on the trained model, feature importance rankings:

1. **`std_time_diff`** (21.7%) - Most important for bot detection
2. **`max_time_diff`** (20.8%) - Second most important
3. **`num_time_events`** (17.6%) - Event volume indicator
4. **`num_behavior_movements`** (17.2%) - Behavioral diversity
5. **`avg_time_diff`** (8.8%) - Timing patterns
6. **`events_per_sec`** (7.3%) - Trading frequency
7. **`total_duration`** (6.7%) - Session length

---

## ⚡ Real-time Features

### Auto-Refresh
- **Dashboard updates**: Every 5 seconds automatically
- **Data freshness**: Configurable time filtering (1-24 hours)
- **Live monitoring**: Continuous analysis of trading events

### Time Range Filtering
- **1 hour**: Default setting for recent activity
- **2-24 hours**: Extended analysis periods
- **0 (all data)**: No time filtering, analyze entire dataset

---

## 🔒 Security & Compliance

### Input Validation
- **JSON validation**: Ensures proper request format
- **Data sanitization**: Validates timestamp formats and numeric values
- **Error handling**: Comprehensive error messages for debugging

### Logging & Audit
- **Request logging**: All API calls logged with timestamps
- **Error tracking**: Detailed error logging for compliance
- **Audit trail**: Complete record of all analyses performed

---

## 🚨 Error Handling

### HTTP Status Codes

| Code | Description | Usage |
|------|-------------|-------|
| 200 | Success | Analysis completed successfully |
| 400 | Bad Request | Invalid input data or format |
| 404 | Not Found | Events file or model not found |
| 500 | Internal Server Error | System or model error |

### Error Response Format

```json
{
  "status": "error",
  "message": "Human-readable error description"
}
```

### Common Error Messages

- **"Request must be JSON with a key 'events' (array)"**: Invalid request format
- **"Missing 'events' in request JSON"**: Missing required data
- **"At least two events are required"**: Insufficient data for analysis
- **"No recent events found"**: Time filtering removed all events
- **"Failed to parse events file"**: File format or corruption issues

---

## 📱 Frontend Integration

### Dashboard Features
- **Real-time updates**: 5-second auto-refresh
- **Interactive charts**: Probability bars and risk indicators
- **File upload**: Manual JSON file analysis
- **Time filtering**: Configurable data freshness
- **Responsive design**: Works on desktop and mobile

### JavaScript Integration

```javascript
// Example: Manual analysis via JavaScript
fetch('/analyze', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    events: tradingEvents
  })
})
.then(response => response.json())
.then(data => {
  if (data.status === 'success') {
    console.log('Classification:', data.classification);
    console.log('Confidence:', data.confidence);
  }
});
```

---

## 🔧 Configuration

### Environment Variables

```bash
# Optional environment variables
FLASK_ENV=development
FLASK_DEBUG=True
LOG_LEVEL=INFO
MAX_EVENT_AGE_HOURS=1
```

### Model Paths

The system automatically detects model files, but paths can be customized:

```python
# Default auto-detection paths
MODEL_PATH = _find_model_path()
FEATURE_INFO_PATH = _find_feature_info_path(MODEL_PATH)
```

---

## 📚 Examples

### Complete Analysis Example

**Request:**
```bash
curl -X POST http://localhost:5000/analyze \
  -H "Content-Type: application/json" \
  -d @trading_events.json
```

**Sample Data (`trading_events.json`):**
```json
{
  "events": [
    {
      "timestamp": "2025-08-11T11:55:00.123Z",
      "action": "buy",
      "price": 100.50,
      "quantity": 100,
      "account_id": "ACC001"
    },
    {
      "timestamp": "2025-08-11T11:55:05.456Z",
      "action": "sell",
      "price": 100.75,
      "quantity": 50,
      "account_id": "ACC001"
    }
  ]
}
```

**Response:**
```json
{
  "status": "success",
  "classification": "human",
  "confidence": 0.92,
  "probabilities": {
    "human": 0.92,
    "moderate_bot": 0.06,
    "advanced_bot": 0.02
  },
  "feature_values": {
    "max_time_diff": 5.333,
    "std_time_diff": 0.0,
    "num_time_events": 2,
    "num_behavior_movements": 2,
    "events_per_sec": 0.375,
    "total_duration": 5.333,
    "avg_time_diff": 5.333
  },
  "assessment_time": "2025-08-11 11:57:00 UTC",
  "recommendations": [
    "Continue routine monitoring",
    "Schedule log analysis for quarterly SEC review",
    "No immediate action required"
  ],
  "account_ids": ["ACC001"]
}
```

---

## 🆘 Support

For API-related questions or issues:

1. **Check the logs**: Review `trading_security_audit.log`
2. **Verify endpoints**: Ensure correct URLs and methods
3. **Test with sample data**: Use provided examples
4. **Check documentation**: Review other docs in this directory

---

**🔌 The Trading Security System API provides a robust, secure interface for automated bot detection and compliance monitoring.** 