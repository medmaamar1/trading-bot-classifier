# 🔍 Feature Engineering

**Technical details of feature extraction and processing in the Trading Security System**

## 🎯 Overview

The Trading Security System automatically extracts behavioral features from raw trading events to identify patterns that distinguish human traders from algorithmic bots. This document explains the mathematical foundations, implementation details, and feature importance analysis.

## 🧮 Feature Extraction Process

### 1. **Data Preprocessing**

#### Input Validation
```python
def extract_features_from_events(events):
    if not isinstance(events, list) or len(events) < 2:
        raise ValueError("At least two events are required to compute time-based features.")
```

**Requirements:**
- Minimum 2 trading events
- Valid timestamp format (ISO 8601)
- Required fields: `timestamp`, `action`, `account_id`

#### Timestamp Parsing
```python
def _parse_timestamp_to_epoch_seconds(ts):
    if isinstance(ts, (int, float)):
        return float(ts)
    if isinstance(ts, str):
        s = ts.strip()
        if s.endswith('Z'):
            s = s[:-1] + '+00:00'
        try:
            return datetime.fromisoformat(s).timestamp()
        except Exception:
            # Fallback parsing for various formats
            for fmt in ("%Y-%m-%dT%H:%M:%S.%f%z", "%Y-%m-%dT%H:%M:%S%z", 
                       "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
                try:
                    dt = datetime.strptime(ts, fmt)
                    if dt.tzinfo is None:
                        dt = dt.replace(tzinfo=timezone.utc)
                    return dt.timestamp()
                except Exception:
                    continue
    raise ValueError(f"Invalid timestamp format: {ts}")
```

**Supported Formats:**
- ISO 8601: `"2025-08-11T11:55:00.123Z"`
- Unix timestamp: `1733925300.123`
- Custom formats: `"2025-08-11 11:55:00"`

### 2. **Feature Calculation**

#### Time-Based Features

**`max_time_diff`** - Maximum time between consecutive events
```python
time_diffs = [t2 - t1 for t1, t2 in zip(times[:-1], times[1:])]
max_time_diff = max(time_diffs)
```

**Mathematical Definition:**
```
max_time_diff = max(Δt₁, Δt₂, ..., Δtₙ₋₁)
where Δtᵢ = tᵢ₊₁ - tᵢ
```

**`std_time_diff`** - Standard deviation of time differences
```python
std_time_diff = statistics.stdev(time_diffs) if len(time_diffs) > 1 else 0.0
```

**Mathematical Definition:**
```
std_time_diff = √(Σ(Δtᵢ - μ)² / (n-1))
where μ = mean(Δtᵢ)
```

**`avg_time_diff`** - Average time between events
```python
avg_time_diff = statistics.mean(time_diffs) if time_diffs else 0.0
```

**Mathematical Definition:**
```
avg_time_diff = Σ(Δtᵢ) / n
```

#### Volume and Frequency Features

**`num_time_events`** - Total number of trading events
```python
num_time_events = len(times)
```

**`events_per_sec`** - Trading frequency
```python
total_duration = times[-1] - times[0]
events_per_sec = (num_time_events / total_duration) if total_duration > 0 else 0.0
```

**Mathematical Definition:**
```
events_per_sec = n / (tₙ - t₁)
where n = number of events, tₙ = last timestamp, t₁ = first timestamp
```

**`total_duration`** - Total session duration
```python
total_duration = times[-1] - times[0]
```

**Mathematical Definition:**
```
total_duration = tₙ - t₁
```

#### Behavioral Features

**`num_behavior_movements`** - Unique trading actions
```python
num_behavior_movements = len(set(actions))
```

**Mathematical Definition:**
```
num_behavior_movements = |{a₁, a₂, ..., aₙ}|
where aᵢ are unique trading actions
```

## 📊 Feature Importance Analysis

### Model Training Insights

Based on the trained machine learning model, feature importance rankings:

| Rank | Feature | Importance | Description |
|------|---------|------------|-------------|
| 1 | `std_time_diff` | 21.7% | **Most critical** - Bot timing consistency |
| 2 | `max_time_diff` | 20.8% | **Second most important** - Extreme timing patterns |
| 3 | `num_time_events` | 17.6% | **Volume indicator** - Trading activity level |
| 4 | `num_behavior_movements` | 17.2% | **Behavioral diversity** - Action variety |
| 5 | `avg_time_diff` | 8.8% | **Timing patterns** - Average intervals |
| 6 | `events_per_sec` | 7.3% | **Frequency** - Trading speed |
| 7 | `total_duration` | 6.7% | **Session length** - Analysis period |

### Why These Features Work

#### **`std_time_diff` (21.7%)**
- **Human traders**: Irregular timing with high variance
- **Bots**: Consistent, predictable timing patterns
- **Detection power**: Strongest discriminator between human and bot behavior

#### **`max_time_diff` (20.8%)**
- **Human traders**: Natural pauses, breaks, decision time
- **Bots**: Continuous operation, minimal gaps
- **Detection power**: Identifies unnatural trading patterns

#### **`num_time_events` (17.6%)**
- **Human traders**: Limited by cognitive capacity
- **Bots**: Can execute hundreds of trades rapidly
- **Detection power**: Volume-based bot identification

#### **`num_behavior_movements` (17.2%)**
- **Human traders**: Diverse trading strategies
- **Bots**: Repetitive, algorithmic patterns
- **Detection power**: Behavioral diversity analysis

## 🔬 Feature Engineering Algorithm

### Complete Implementation

```python
def extract_features_from_events(events):
    """
    Extract behavioral features from trading events.
    
    Args:
        events (list): List of trading event dictionaries
        
    Returns:
        dict: Dictionary containing extracted features
        
    Raises:
        ValueError: If insufficient data or invalid format
    """
    if not isinstance(events, list) or len(events) < 2:
        raise ValueError("At least two events are required to compute time-based features.")

    # Filter and parse timestamps
    parsed = []
    account_ids = set()
    
    for ev in events:
        if 'timestamp' in ev:
            try:
                # Parse timestamp to epoch seconds
                timestamp = _parse_timestamp_to_epoch_seconds(ev['timestamp'])
                action = ev.get('action', '')
                
                parsed.append((timestamp, action))
                
                # Collect account IDs
                if 'account_id' in ev:
                    account_ids.add(ev['account_id'])
            except Exception:
                # Skip events with invalid timestamps
                continue

    if len(parsed) < 2:
        raise ValueError("Not enough valid timestamps to compute features.")

    # Sort by timestamp for chronological analysis
    parsed.sort(key=lambda x: x[0])
    times = [t for t, _ in parsed]
    actions = [a for _, a in parsed]

    # Calculate time differences between consecutive events
    time_diffs = [t2 - t1 for t1, t2 in zip(times[:-1], times[1:])]

    # Extract features
    features = {
        'max_time_diff': max(time_diffs),
        'std_time_diff': statistics.stdev(time_diffs) if len(time_diffs) > 1 else 0.0,
        'num_time_events': len(times),
        'num_behavior_movements': len(set(actions)),
        'total_duration': times[-1] - times[0],
        'events_per_sec': (len(times) / (times[-1] - times[0])) if (times[-1] - times[0]) > 0 else 0.0,
        'avg_time_diff': statistics.mean(time_diffs) if time_diffs else 0.0,
        'account_ids': list(account_ids)
    }
    
    return features
```

### Feature Validation

```python
def validate_features(features):
    """
    Validate extracted features for reasonable ranges.
    
    Args:
        features (dict): Extracted feature dictionary
        
    Returns:
        bool: True if features are valid
    """
    # Time-based validations
    if features['max_time_diff'] < 0:
        return False
    
    if features['std_time_diff'] < 0:
        return False
    
    if features['total_duration'] < 0:
        return False
    
    if features['avg_time_diff'] < 0:
        return False
    
    # Count validations
    if features['num_time_events'] < 2:
        return False
    
    if features['num_behavior_movements'] < 1:
        return False
    
    # Frequency validation
    if features['events_per_sec'] < 0:
        return False
    
    return True
```

## 📈 Feature Scaling and Normalization

### Preprocessing for Model Input

```python
def preprocess_features_for_model(features_dict, feature_names):
    """
    Prepare features for machine learning model input.
    
    Args:
        features_dict (dict): Raw feature dictionary
        feature_names (list): Required feature names in order
        
    Returns:
        numpy.ndarray: Reshaped feature array for model
    """
    # Extract features in correct order, excluding account_ids
    feature_values = [features_dict.get(f, 0.0) for f in feature_names if f != 'account_ids']
    
    # Convert to numpy array and reshape for model input
    features = np.array(feature_values).reshape(1, -1)
    
    return features
```

### Feature Statistics

**Typical Ranges (from training data):**

| Feature | Min | Max | Mean | Std Dev |
|---------|-----|-----|------|---------|
| `max_time_diff` | 0.001 | 3600.0 | 45.2 | 180.5 |
| `std_time_diff` | 0.0 | 1200.0 | 23.1 | 89.3 |
| `num_time_events` | 2 | 10000 | 156.7 | 445.2 |
| `num_behavior_movements` | 1 | 50 | 8.3 | 12.1 |
| `events_per_sec` | 0.001 | 100.0 | 2.1 | 8.7 |
| `total_duration` | 0.001 | 86400.0 | 1800.5 | 5400.2 |
| `avg_time_diff` | 0.001 | 1800.0 | 22.8 | 89.1 |

## 🎯 Feature Engineering Best Practices

### 1. **Data Quality**
- Validate timestamps before processing
- Handle missing or corrupted data gracefully
- Ensure chronological ordering of events

### 2. **Performance Optimization**
- Use efficient data structures (sets for unique counts)
- Minimize memory allocations
- Vectorize calculations where possible

### 3. **Robustness**
- Handle edge cases (single events, zero durations)
- Provide meaningful error messages
- Log feature extraction failures

### 4. **Extensibility**
- Modular feature calculation functions
- Easy addition of new features
- Configurable feature parameters

## 🔄 Feature Engineering Pipeline

### Complete Workflow

```
Raw Trading Events
        ↓
   Timestamp Parsing
        ↓
   Chronological Sorting
        ↓
   Time Difference Calculation
        ↓
   Feature Extraction
        ↓
   Feature Validation
        ↓
   Model Preprocessing
        ↓
   Machine Learning Model
```

### Error Handling

```python
def robust_feature_extraction(events):
    """
    Robust feature extraction with comprehensive error handling.
    
    Args:
        events (list): Raw trading events
        
    Returns:
        tuple: (features, success, error_message)
    """
    try:
        # Validate input
        if not events or len(events) < 2:
            return None, False, "Insufficient data for analysis"
        
        # Extract features
        features = extract_features_from_events(events)
        
        # Validate features
        if not validate_features(features):
            return None, False, "Invalid feature values detected"
        
        return features, True, None
        
    except ValueError as e:
        return None, False, f"Data validation error: {str(e)}"
    except Exception as e:
        return None, False, f"Unexpected error: {str(e)}"
```

## 🧪 Testing Feature Engineering

### Unit Tests

```python
def test_feature_extraction():
    """Test feature extraction with sample data."""
    
    # Sample trading events
    test_events = [
        {"timestamp": "2025-08-11T11:55:00.000Z", "action": "buy", "account_id": "ACC001"},
        {"timestamp": "2025-08-11T11:55:05.000Z", "action": "sell", "account_id": "ACC001"},
        {"timestamp": "2025-08-11T11:55:10.000Z", "action": "buy", "account_id": "ACC001"}
    ]
    
    # Extract features
    features = extract_features_from_events(test_events)
    
    # Assertions
    assert features['num_time_events'] == 3
    assert features['total_duration'] == 10.0
    assert features['max_time_diff'] == 5.0
    assert features['num_behavior_movements'] == 2
    assert "ACC001" in features['account_ids']
```

### Integration Tests

```python
def test_end_to_end_analysis():
    """Test complete feature extraction to model prediction pipeline."""
    
    # Load test events
    with open('test_events.json', 'r') as f:
        test_events = json.load(f)
    
    # Extract features
    features = extract_features_from_events(test_events)
    
    # Preprocess for model
    model_input = preprocess_features_for_model(features, required_features)
    
    # Make prediction
    prediction = model.predict(model_input)
    
    # Verify output
    assert prediction is not None
    assert len(prediction) > 0
```

## 📚 Advanced Feature Engineering

### Custom Features

The system can be extended with additional features:

```python
def extract_advanced_features(events):
    """Extract advanced behavioral features."""
    
    # Basic features
    basic_features = extract_features_from_events(events)
    
    # Advanced features
    advanced_features = {
        'price_volatility': calculate_price_volatility(events),
        'quantity_patterns': analyze_quantity_patterns(events),
        'time_of_day_patterns': extract_time_patterns(events),
        'market_impact': estimate_market_impact(events)
    }
    
    # Combine features
    all_features = {**basic_features, **advanced_features}
    
    return all_features
```

### Feature Selection

```python
def select_optimal_features(feature_importance, threshold=0.05):
    """
    Select features based on importance threshold.
    
    Args:
        feature_importance (dict): Feature importance scores
        threshold (float): Minimum importance threshold
        
    Returns:
        list: Selected feature names
    """
    selected_features = [
        feature for feature, importance in feature_importance.items()
        if importance >= threshold
    ]
    
    return selected_features
```

## 🔮 Future Enhancements

### Planned Features

1. **Market Microstructure Features**
   - Bid-ask spread analysis
   - Order book imbalance
   - Market impact assessment

2. **Behavioral Pattern Recognition**
   - Trading strategy identification
   - Risk tolerance analysis
   - Market timing patterns

3. **Real-time Feature Updates**
   - Streaming feature calculation
   - Adaptive feature selection
   - Dynamic importance weighting

### Research Directions

- **Deep Learning Features**: Neural network-based feature extraction
- **Temporal Patterns**: Long-term behavioral analysis
- **Multi-modal Features**: Integration of news, social media, and market data

---

**🔍 The feature engineering system provides a robust, mathematically sound foundation for identifying trading behavior patterns and detecting algorithmic bots.** 