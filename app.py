from flask import Flask, render_template, request, jsonify
import joblib
import numpy as np
import json
import os
import logging
from datetime import datetime, timezone, timedelta
import statistics
from pathlib import Path
from typing import Optional

# Configure professional logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("trading_security_audit.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("StockExchangeSecurity")

app = Flask(__name__)

class TradingSecuritySystem:
    def __init__(self, model_path: Path, feature_info_path: Optional[Path] = None):
        """Initialize the trading security system with metadata validation"""
        self.model = None
        self.feature_names = []
        self.label_map = {}
        self.feature_importances = {}
        
        # Normalize to Path
        model_path = Path(model_path)
        if feature_info_path is not None:
            feature_info_path = Path(feature_info_path)

        model_dir = model_path.parent
        
        # Resolve feature info if not provided
        if feature_info_path is None:
            candidates = [
                model_dir / 'feature_info.json',
                model_dir.parent / 'feature_info.json',
                Path(__file__).parent / 'feature_info.json',
                Path.cwd() / 'feature_info.json',
            ]
            feature_info_path = next((p for p in candidates if p.exists()), None)
        
        # Validate critical files exist
        if not model_path.exists():
            logger.critical(f"Security model not found at {model_path}")
            raise FileNotFoundError("Critical security component missing")
            
        if feature_info_path is None or not feature_info_path.exists():
            logger.critical(f"Feature metadata not found near model; looked for 'feature_info.json' next to the model and project root")
            raise FileNotFoundError("Required feature information missing")
        
        try:
            # Load model
            self.model = joblib.load(model_path)
            
            # Load feature metadata
            with open(feature_info_path, 'r') as f:
                feature_info = json.load(f)
                
            # Extract required features
            self.feature_names = feature_info['required_features']
            
            # Create reverse label mapping (integer to string)
            self.label_map = {}
            for label_str, label_int in feature_info['label_map'].items():
                if isinstance(label_int, int):
                    if label_int not in self.label_map:
                        primary_label = label_str
                        if label_str == "mod_bot" and "moderate_bot" in feature_info['label_map']:
                            primary_label = "moderate_bot"
                        elif label_str == "adv_bot" and "advanced_bot" in feature_info['label_map']:
                            primary_label = "advanced_bot"
                        self.label_map[label_int] = primary_label
            
            # Extract feature importances
            self.feature_importances = feature_info.get('feature_importances', {})
            
            logger.info(f"Model loaded successfully from {model_path}")
            logger.info(f"Requires {len(self.feature_names)} features: {', '.join(self.feature_names)}")
            logger.info(f"Label mapping: {self.label_map}")
            
        except Exception as e:
            logger.error(f"Initialization failed: {str(e)}")
            raise

    def analyze_trading_behavior(self, features):
        """Perform trading behavior analysis"""
        try:
            # Get prediction probabilities
            probabilities = self.model.predict_proba(features)[0]
            prediction = self.model.predict(features)[0]
            
            return {
                "classification": self.label_map.get(prediction, "Unknown Behavior"),
                "confidence": probabilities[prediction],
                "probabilities": probabilities,
                "prediction": prediction,
                "assessment_time": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"),
                "features": features.flatten().tolist()
            }
        except Exception as e:
            logger.error(f"Behavior analysis failed: {str(e)}")
            raise

# Initialize the security system

def _find_model_path() -> Path:
    project_root = Path(__file__).parent
    candidates = [
        project_root / 'bot_detection_model.pkl',
        project_root / 'bot_detection_model' / 'bot_detection_model.pkl',
        Path.cwd() / 'bot_detection_model.pkl',
        Path.cwd() / 'bot_detection_model' / 'bot_detection_model.pkl',
    ]
    for p in candidates:
        if p.exists():
            return p.resolve()
    # Fallback: recursive search from project root
    for p in project_root.rglob('bot_detection_model.pkl'):
        return p.resolve()
    raise FileNotFoundError("Could not locate 'bot_detection_model.pkl'. Place it in the project root or in 'bot_detection_model/'.")


def _find_feature_info_path(model_path: Path) -> Optional[Path]:
    candidates = [
        model_path.parent / 'feature_info.json',
        model_path.parent.parent / 'feature_info.json',
        Path(__file__).parent / 'feature_info.json',
        Path.cwd() / 'feature_info.json',
    ]
    for p in candidates:
        if p.exists():
            return p.resolve()
    # Fallback: recursive search from project root
    for p in Path(__file__).parent.rglob('feature_info.json'):
        return p.resolve()
    return None

# Discover model/feature paths (existing logic)
MODEL_PATH = _find_model_path()
FEATURE_INFO_PATH = _find_feature_info_path(MODEL_PATH)
security_system = TradingSecuritySystem(MODEL_PATH, FEATURE_INFO_PATH)

# Configurable events file path for automatic analysis
EVENTS_FILE_PATH = (Path(__file__).parent / 'data' / 'events.json').resolve()

# Configuration for event filtering
MAX_EVENT_AGE_HOURS = 1  # Only analyze events from the last hour


def _filter_recent_events(events, max_age_hours=1):
    """Filter events to only include recent ones (within max_age_hours)"""
    if not events:
        return []
    
    current_time = datetime.now(timezone.utc)
    cutoff_time = current_time - timedelta(hours=max_age_hours)
    
    recent_events = []
    for event in events:
        try:
            event_time = _parse_timestamp_to_epoch_seconds(event['timestamp'])
            event_datetime = datetime.fromtimestamp(event_time, tz=timezone.utc)
            
            if event_datetime >= cutoff_time:
                recent_events.append(event)
        except Exception:
            # Skip events with invalid timestamps
            continue
    
    return recent_events


def _load_events_from_file(path: Path, max_age_hours: int = MAX_EVENT_AGE_HOURS):
    """Load events from file and filter by time."""
    if not path.exists():
        raise FileNotFoundError(f"Events file not found at {path}")
    try:
        text = path.read_text(encoding='utf-8').strip()
        if not text:
            raise ValueError("Events file is empty")
        # Support JSON array or newline-delimited JSON
        if text.startswith('['):
            events = json.loads(text)
        else:
            events = []
            for line in text.splitlines():
                line = line.strip()
                if line:
                    events.append(json.loads(line))
        
        # Filter to only recent events (within last hour by default)
        recent_events = _filter_recent_events(events, max_age_hours=max_age_hours)
        
        if not recent_events:
            raise ValueError("No recent events found (all events are older than 1 hour)")
        
        logger.info(f"Loaded {len(recent_events)} recent events from {len(events)} total events")
        return recent_events
        
    except Exception as e:
        raise ValueError(f"Failed to parse events file: {e}")


@app.route('/analyze', methods=['POST'])
def analyze():
    """Analyze trading behavior data from raw event data (JSON)."""
    try:
        if not request.is_json:
                return jsonify({
                    "status": "error",
                "message": "Request must be JSON with a key 'events' (array)."
                }), 400

        data = request.get_json(silent=True) or {}
        events = data.get('events')
        if not events:
                return jsonify({
                    "status": "error",
                "message": "Missing 'events' in request JSON."
                }), 400
        
        # Extract features from events
        features_dict = extract_features_from_events(events)
        feature_values = [features_dict.get(f, 0.0) for f in security_system.feature_names if f != 'account_ids']
        account_ids = features_dict.get('account_ids', [])
        
        # Convert to numpy array
        features = np.array(feature_values).reshape(1, -1)
        
        # Analyze trading behavior
        analysis = security_system.analyze_trading_behavior(features)
        
        # Prepare response
        response = {
            "status": "success",
            "classification": analysis['classification'],
            "confidence": analysis['confidence'],
            "probabilities": {
                security_system.label_map[i]: prob 
                for i, prob in enumerate(analysis['probabilities'])
            },
            "feature_values": dict(zip(security_system.feature_names, analysis['features'])),
            "assessment_time": analysis['assessment_time'],
            "recommendations": generate_recommendations(analysis['classification']),
            "account_ids": account_ids
        }
        
        return jsonify(response)
    
    except Exception as e:
        logger.error(f"Analysis failed: {str(e)}")
        return jsonify({
            "status": "error",
            "message": f"Internal server error during analysis: {str(e)}"
        }), 500


@app.route('/analyze-file', methods=['GET'])
def analyze_file():
    """Analyze trading behavior by loading events from server-side file path."""
    try:
        # Get time range from request parameters, default to 1 hour
        time_range_hours = request.args.get('time_range', 1, type=int)
        
        # If time_range is 0, don't filter by time (analyze all data)
        if time_range_hours == 0:
            events = _load_events_from_file_no_filter(EVENTS_FILE_PATH)
        else:
            events = _load_events_from_file(EVENTS_FILE_PATH, max_age_hours=time_range_hours)
            
        features_dict = extract_features_from_events(events)
        feature_values = [features_dict.get(f, 0.0) for f in security_system.feature_names if f != 'account_ids']
        account_ids = features_dict.get('account_ids', [])
        
        features = np.array(feature_values).reshape(1, -1)
        analysis = security_system.analyze_trading_behavior(features)
        
        response = {
            "status": "success",
            "classification": analysis['classification'],
            "confidence": analysis['confidence'],
            "probabilities": {
                security_system.label_map[i]: prob
                for i, prob in enumerate(analysis['probabilities'])
            },
            "feature_values": dict(zip(security_system.feature_names, analysis['features'])),
            "assessment_time": analysis['assessment_time'],
            "recommendations": generate_recommendations(analysis['classification']),
            "account_ids": account_ids
        }
        return jsonify(response)
    except FileNotFoundError as e:
        logger.error(str(e))
        return jsonify({"status": "error", "message": str(e)}), 404
    except Exception as e:
        logger.error(f"Analysis from file failed: {str(e)}")
        return jsonify({"status": "error", "message": f"Analysis from file failed: {str(e)}"}), 500


def _load_events_from_file_no_filter(path: Path):
    """Load events from file without time filtering"""
    if not path.exists():
        raise FileNotFoundError(f"Events file not found at {path}")
    try:
        text = path.read_text(encoding='utf-8').strip()
        if not text:
            raise ValueError("Events file is empty")
        # Support JSON array or newline-delimited JSON
        if text.startswith('['):
            events = json.loads(text)
        else:
            events = []
            for line in text.splitlines():
                line = line.strip()
                if line:
                    events.append(json.loads(line))
        
        logger.info(f"Loaded {len(events)} total events (no time filtering)")
        return events
        
    except Exception as e:
        raise ValueError(f"Failed to parse events file: {e}")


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
            for fmt in ("%Y-%m-%dT%H:%M:%S.%f%z", "%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
                try:
                    dt = datetime.strptime(ts, fmt)
                    if dt.tzinfo is None:
                        dt = dt.replace(tzinfo=timezone.utc)
                    return dt.timestamp()
                except Exception:
                    continue
    raise ValueError(f"Invalid timestamp format: {ts}")


def extract_features_from_events(events):
    if not isinstance(events, list) or len(events) < 2:
        raise ValueError("At least two events are required to compute time-based features.")

    # Filter and parse timestamps
    parsed = []
    account_ids = set()
    for ev in events:
        if 'timestamp' in ev:
            try:
                parsed.append((_parse_timestamp_to_epoch_seconds(ev['timestamp']), ev.get('action', '')))
                if 'account_id' in ev:
                    account_ids.add(ev['account_id'])
            except Exception:
                continue

    if len(parsed) < 2:
        raise ValueError("Not enough valid timestamps to compute features.")

    # Sort by time
    parsed.sort(key=lambda x: x[0])
    times = [t for t, _ in parsed]
    actions = [a for _, a in parsed]

    time_diffs = [t2 - t1 for t1, t2 in zip(times[:-1], times[1:])]

    max_time_diff = max(time_diffs)
    std_time_diff = statistics.stdev(time_diffs) if len(time_diffs) > 1 else 0.0
    num_time_events = len(times)
    num_behavior_movements = len(set(actions))
    total_duration = times[-1] - times[0]
    events_per_sec = (num_time_events / total_duration) if total_duration > 0 else 0.0
    avg_time_diff = statistics.mean(time_diffs) if time_diffs else 0.0

    return {
        'max_time_diff': max_time_diff,
        'std_time_diff': std_time_diff,
        'num_time_events': num_time_events,
        'num_behavior_movements': num_behavior_movements,
        'events_per_sec': events_per_sec,
        'total_duration': total_duration,
        'avg_time_diff': avg_time_diff,
        'account_ids': list(account_ids)
    }


@app.route('/')
def index():
    """Render the main dashboard interface"""
    feature_importances = security_system.feature_importances
    return render_template('Dashboard.html', features=security_system.feature_names, feature_importances=feature_importances, events_file_path=str(EVENTS_FILE_PATH))


def generate_recommendations(classification):
    """Generate professional compliance recommendations"""
    classification = classification.lower()
    recommendations = []
    
    if "bot" in classification:
        recommendations = [
            "Initiate SEC Rule 15c3-5 compliance protocol",
            "Freeze account for manual review (FINRA Rule 3110)",
            "Notify Market Surveillance Department",
            "Preserve trading logs for regulatory audit"
        ]
        
        if "advanced" in classification:
            recommendations.append("Initiate advanced threat response protocol")
        elif "moderate" in classification:
            recommendations.append("Flag for enhanced monitoring")
    else:
        recommendations = [
            "Continue routine monitoring",
            "Schedule log analysis for quarterly SEC review",
            "No immediate action required"
        ]
    
    return recommendations

if __name__ == "__main__":
    # Ensure data directory exists
    EVENTS_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    # Create a default events.json if it doesn't exist
    if not EVENTS_FILE_PATH.exists():
        default_events = [
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "action": "test",
                "price": 100.00,
                "quantity": 1,
                "account_id": "TEST001"
            }
        ]
        with open(EVENTS_FILE_PATH, 'w') as f:
            json.dump(default_events, f, indent=2)
        logger.info(f"Created default events file at {EVENTS_FILE_PATH}")
    
    app.run(host='0.0.0.0', port=5000, debug=True)