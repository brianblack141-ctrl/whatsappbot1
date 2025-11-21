from flask import Flask, request, jsonify
import requests
import json

app = Flask(__name__)

# Your Authkey credentials
AUTH_KEY = 'abb6b37457f3045d'  # Your auth key
BASE_URL = 'https://api.authkey.io/request'  # Authkey API endpoint

# In-memory storage (use database in production)
user_sessions = {}

# Menu options
MAIN_MENU = """
🌟 *Welcome to Demo Bot!*

Please choose an option:

1️⃣ View Services
2️⃣ Check Prices
3️⃣ Contact Support
4️⃣ About Us

Reply with a number (1-4)
"""

SERVICES_MENU = """
📋 *Our Services:*

• Web Development
• Mobile Apps
• Digital Marketing
• Consulting

Reply *menu* to go back
"""

PRICES_MENU = """
💰 *Price List:*

• Basic Package - KES 5,000
• Standard Package - KES 15,000
• Premium Package - KES 30,000

Reply *menu* to go back
"""

SUPPORT_INFO = """
📞 *Contact Support:*

Email: support@example.com
Phone: +254 712 345 678
Hours: Mon-Fri 9AM-5PM

Reply *menu* to go back
"""

ABOUT_INFO = """
ℹ️ *About Us:*

We are a digital solutions company
helping businesses grow online.

Founded: 2024
Location: Nairobi, Kenya

Reply *menu* to go back
"""

def send_whatsapp_message(phone_number, message):
    """Send WhatsApp message via Authkey API"""
    
    # Format phone number (remove + if present)
    if phone_number.startswith('+'):
        phone_number = phone_number[1:]
    
    # Authkey API request
    payload = {
        'authkey': AUTH_KEY,
        'mobile': phone_number,
        'message': message,
        'country_code': '254'  # Kenya country code
    }
    
    try:
        response = requests.post(BASE_URL, data=payload)
        print(f"📤 Sent to {phone_number}: {response.status_code}")
        print(f"Response: {response.text}")
        return response.json()
    except Exception as e:
        print(f"❌ Error sending message: {e}")
        return None

@app.route('/webhook', methods=['POST'])
def webhook():
    """Receive incoming WhatsApp messages from Authkey"""
    
    try:
        # Get incoming message data
        data = request.get_json()
        print(f"📥 Received webhook: {json.dumps(data, indent=2)}")
        
        # Extract message details (format depends on Authkey's webhook structure)
        # You'll need to adjust these based on actual webhook format
        
        # Common formats from WhatsApp APIs:
        if 'message' in data:
            phone_number = data.get('from', '')
            incoming_message = data.get('message', '').strip().lower()
            
            # Process the message
            response = process_message(phone_number, incoming_message)
            
            # Send response
            if response:
                send_whatsapp_message(phone_number, response)
        
        return jsonify({'status': 'success'}), 200
        
    except Exception as e:
        print(f"❌ Webhook error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

def process_message(phone_number, message):
    """Process incoming message and return appropriate response"""
    
    print(f"💬 Processing from {phone_number}: {message}")
    
    # Initialize user session if new
    if phone_number not in user_sessions:
        user_sessions[phone_number] = {'state': 'new'}
    
    # Handle menu navigation
    if message == 'menu' or message == 'start' or user_sessions[phone_number]['state'] == 'new':
        user_sessions[phone_number]['state'] = 'main_menu'
        return MAIN_MENU
    
    # Handle menu options
    if message == '1':
        user_sessions[phone_number]['state'] = 'services'
        return SERVICES_MENU
    
    elif message == '2':
        user_sessions[phone_number]['state'] = 'prices'
        return PRICES_MENU
    
    elif message == '3':
        user_sessions[phone_number]['state'] = 'support'
        return SUPPORT_INFO
    
    elif message == '4':
        user_sessions[phone_number]['state'] = 'about'
        return ABOUT_INFO
    
    # Default response for unrecognized input
    else:
        return "❓ Sorry, I didn't understand that.\n\nReply *menu* to see options."

@app.route('/send', methods=['POST'])
def send_message():
    """Manual endpoint to send messages (for testing)"""
    
    try:
        data = request.get_json()
        phone = data.get('phone')
        message = data.get('message', MAIN_MENU)
        
        if not phone:
            return jsonify({'error': 'Phone number required'}), 400
        
        result = send_whatsapp_message(phone, message)
        return jsonify({'status': 'sent', 'result': result}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/test', methods=['GET'])
def test():
    """Test endpoint to verify server is running"""
    return jsonify({
        'status': 'running',
        'message': 'Authkey WhatsApp Bot is active!',
        'endpoints': {
            'webhook': '/webhook (POST)',
            'send': '/send (POST)',
            'test': '/test (GET)'
        }
    }), 200

@app.route('/', methods=['GET'])
def home():
    """Home endpoint"""
    return """
    <html>
        <head>
            <title>WhatsApp Bot</title>
            <style>
                body {
                    font-family: Arial, sans-serif;
                    max-width: 800px;
                    margin: 50px auto;
                    padding: 20px;
                    background: #f5f5f5;
                }
                .container {
                    background: white;
                    padding: 30px;
                    border-radius: 10px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }
                h1 { color: #25D366; }
                .endpoint { 
                    background: #f0f0f0;
                    padding: 10px;
                    margin: 10px 0;
                    border-radius: 5px;
                }
                code {
                    background: #e0e0e0;
                    padding: 2px 6px;
                    border-radius: 3px;
                }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🤖 WhatsApp Bot Running!</h1>
                <p>Your Authkey WhatsApp bot is active and ready.</p>
                
                <h2>Available Endpoints:</h2>
                
                <div class="endpoint">
                    <strong>POST /webhook</strong><br>
                    Receives incoming WhatsApp messages from Authkey
                </div>
                
                <div class="endpoint">
                    <strong>POST /send</strong><br>
                    Send test message<br>
                    Body: <code>{"phone": "254712345678", "message": "Hello"}</code>
                </div>
                
                <div class="endpoint">
                    <strong>GET /test</strong><br>
                    Test if server is running
                </div>
                
                <h2>Next Steps:</h2>
                <ol>
                    <li>Deploy this to Railway</li>
                    <li>Get your Railway URL</li>
                    <li>Configure webhook in Authkey dashboard</li>
                    <li>Test by messaging your WhatsApp number</li>
                </ol>
            </div>
        </body>
    </html>
    """

if __name__ == '__main__':
    print("🚀 Starting WhatsApp Bot...")
    print("📱 Authkey Integration Active")
    print("🌐 Server running on http://localhost:5000")
    print("\n✅ Ready to receive messages!")
    
    # Run Flask app
    app.run(debug=True, host='0.0.0.0', port=5000)
