"""
Basic Flask server for Medora AI Backend
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import uuid
from datetime import datetime, timedelta

app = Flask(__name__)
CORS(app)

# Mock data storage
users_db = {}
conversations_db = {}

# Mock AI responses
MOCK_AI_RESPONSES = {
    "greeting": "Hello! I'm Medora, your AI healthcare assistant. How can I help you today?",
    "symptoms": "I understand you're experiencing symptoms. Let me help you analyze them. Please describe your symptoms in detail.",
    "general": "I'm here to help with your healthcare questions. What would you like to know?",
    "medical": "I can help you with medical information, symptom analysis, and health advice. What specific question do you have?",
}

def get_ai_response(message, language="en"):
    """Generate mock AI response"""
    message_lower = message.lower()
    
    if any(word in message_lower for word in ["hello", "hi", "hey", "start"]):
        response = MOCK_AI_RESPONSES["greeting"]
        intent = "greeting"
    elif any(word in message_lower for word in ["symptom", "pain", "hurt", "ache"]):
        response = MOCK_AI_RESPONSES["symptoms"]
        intent = "symptom_analysis"
    elif any(word in message_lower for word in ["medical", "health", "doctor", "treatment"]):
        response = MOCK_AI_RESPONSES["medical"]
        intent = "medical_question"
    else:
        response = MOCK_AI_RESPONSES["general"]
        intent = "general_question"
    
    return {
        "response": response,
        "confidence": 0.95,
        "intent": intent,
        "timestamp": datetime.utcnow().isoformat()
    }

def create_mock_token(user_id):
    """Create a mock JWT token"""
    return f"mock_token_{user_id}_{datetime.utcnow().timestamp()}"

def verify_token(token):
    """Verify a mock JWT token"""
    if token.startswith("mock_token_"):
        parts = token.split("_")
        if len(parts) >= 3:
            return parts[2]  # Return user_id
    return None

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "version": "1.0.0",
        "ai_models_loaded": True,
        "timestamp": datetime.utcnow().isoformat()
    })

@app.route('/auth/register', methods=['POST'])
def register_user():
    """Register new user"""
    data = request.get_json()
    
    user_id = str(uuid.uuid4())
    
    # Check if user already exists
    if data['email'] in [u["email"] for u in users_db.values()]:
        return jsonify({"error": "User already exists"}), 400
    
    # Create user
    user_data = {
        "id": user_id,
        "email": data['email'],
        "username": data['username'],
        "full_name": data['full_name'],
        "role": data.get('role', 'Patient'),
        "preferred_language": data.get('preferred_language', 'en'),
        "password": data['password'],
        "created_at": datetime.utcnow().isoformat()
    }
    
    users_db[user_id] = user_data
    conversations_db[user_id] = []
    
    # Create token
    token = create_mock_token(user_id)
    
    return jsonify({
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user_id,
            "email": user_data["email"],
            "username": user_data["username"],
            "full_name": user_data["full_name"],
            "role": user_data["role"],
            "preferred_language": user_data["preferred_language"],
            "created_at": user_data["created_at"]
        }
    })

@app.route('/auth/login', methods=['POST'])
def login_user():
    """Authenticate user"""
    data = request.get_json()
    
    # Find user by email
    user_data = None
    user_id = None
    
    for uid, user in users_db.items():
        if user["email"] == data['email'] and user["password"] == data['password']:
            user_data = user
            user_id = uid
            break
    
    if not user_data:
        return jsonify({"error": "Invalid credentials"}), 401
    
    # Create token
    token = create_mock_token(user_id)
    
    return jsonify({
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user_id,
            "email": user_data["email"],
            "username": user_data["username"],
            "full_name": user_data["full_name"],
            "role": user_data["role"],
            "preferred_language": user_data["preferred_language"],
            "created_at": user_data["created_at"]
        }
    })

@app.route('/conversation/chat', methods=['POST'])
def chat_conversation():
    """Chat with AI"""
    # Get token from header
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({"error": "Invalid authorization header"}), 401
    
    token = auth_header.split(' ')[1]
    user_id = verify_token(token)
    
    if not user_id:
        return jsonify({"error": "Invalid token"}), 401
    
    data = request.get_json()
    
    # Generate AI response
    ai_response = get_ai_response(data['message'], data.get('language', 'en'))
    
    # Store conversation
    conversation_entry = {
        "user_message": data['message'],
        "ai_response": ai_response,
        "timestamp": datetime.utcnow().isoformat(),
        "language": data.get('language', 'en')
    }
    
    if user_id not in conversations_db:
        conversations_db[user_id] = []
    
    conversations_db[user_id].append(conversation_entry)
    
    return jsonify(ai_response)

@app.route('/user/profile', methods=['GET'])
def get_user_profile():
    """Get user profile"""
    # Get token from header
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({"error": "Invalid authorization header"}), 401
    
    token = auth_header.split(' ')[1]
    user_id = verify_token(token)
    
    if not user_id:
        return jsonify({"error": "Invalid token"}), 401
    
    if user_id not in users_db:
        return jsonify({"error": "User not found"}), 404
    
    user_data = users_db[user_id]
    
    return jsonify({
        "id": user_id,
        "email": user_data["email"],
        "username": user_data["username"],
        "full_name": user_data["full_name"],
        "role": user_data["role"],
        "preferred_language": user_data["preferred_language"],
        "created_at": user_data["created_at"]
    })

@app.route('/medical/analyze-image', methods=['POST'])
def analyze_medical_image():
    """Analyze medical image (mock)"""
    # Get token from header
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({"error": "Invalid authorization header"}), 401
    
    token = auth_header.split(' ')[1]
    user_id = verify_token(token)
    
    if not user_id:
        return jsonify({"error": "Invalid token"}), 401
    
    data = request.get_json()
    
    return jsonify({
        "analysis_id": str(uuid.uuid4()),
        "user_id": user_id,
        "image_type": data.get("image_type", "general"),
        "analysis_result": {
            "findings": "No significant abnormalities detected",
            "confidence": 0.85
        },
        "ai_explanation": "The image appears to be normal with no significant medical findings.",
        "confidence_score": 0.85,
        "severity_level": "normal",
        "created_at": datetime.utcnow().isoformat()
    })

@app.route('/medical/symptom-analysis', methods=['POST'])
def analyze_symptoms():
    """Analyze symptoms (mock)"""
    # Get token from header
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({"error": "Invalid authorization header"}), 401
    
    token = auth_header.split(' ')[1]
    user_id = verify_token(token)
    
    if not user_id:
        return jsonify({"error": "Invalid token"}), 401
    
    data = request.get_json()
    
    return jsonify({
        "symptoms": data['message'].split(),
        "analysis": "Based on the symptoms described, I recommend consulting with a healthcare provider for proper evaluation.",
        "recommendations": [
            "Schedule an appointment with your doctor",
            "Monitor your symptoms",
            "Keep a symptom diary"
        ],
        "severity": "medium",
        "created_at": datetime.utcnow().isoformat()
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True) 