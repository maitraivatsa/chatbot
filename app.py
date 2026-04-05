"""
NOVA AI Virtual Assistant — Flask Application
A professional AI-powered virtual assistant with voice and text interaction.
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from core.gemini_engine import GeminiEngine
from core.command_router import CommandRouter
from core.local_handler import LocalCommandHandler
from config import Config
import datetime

# Initialize Flask
app = Flask(__name__)
app.config["SECRET_KEY"] = Config.SECRET_KEY
CORS(app)

# Initialize core components
gemini = GeminiEngine()
router = CommandRouter()
local_handler = LocalCommandHandler()


@app.route("/")
def index():
    """Serve the main UI."""
    return render_template("index.html", assistant_name=Config.NOVA_NAME)


@app.route("/api/chat", methods=["POST"])
def chat():
    """Process a chat message from the user."""
    data = request.get_json()
    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({"error": "No message provided"}), 400

    # Step 1: Try to handle locally (no API call)
    local_result = local_handler.try_handle(user_message)

    if local_result:
        # Handled locally — no Gemini API call needed!
        ai_response = local_result
    else:
        # Step 2: Fall back to Gemini AI for complex queries
        ai_response = gemini.process_message(user_message)

    action = ai_response.get("action", "CHAT")
    params = ai_response.get("params", {})
    response_text = ai_response.get("response", "I'm not sure how to respond.")

    # Execute the command if it's not just chat
    exec_result = router.execute(action, params)

    # Build the response
    result = {
        "response": response_text,
        "action": action,
        "params": params,
        "execution": exec_result,
        "timestamp": datetime.datetime.now().isoformat(),
    }

    return jsonify(result)


@app.route("/api/system-info", methods=["GET"])
def system_info():
    """Get current system information."""
    from modules.system_monitor import SystemMonitor

    monitor = SystemMonitor()
    info = monitor.get_all_info()
    return jsonify(info)


@app.route("/api/alarms", methods=["GET"])
def get_alarms():
    """Get active alarms."""
    alarms = router.get_active_alarms()
    triggered = router.alarm_manager.get_triggered_alarms()
    return jsonify({"active": alarms, "triggered": triggered})


@app.route("/api/alarms/<alarm_id>", methods=["DELETE"])
def cancel_alarm(alarm_id):
    """Cancel an alarm."""
    result = router.cancel_alarm(alarm_id)
    return jsonify(result)


@app.route("/api/reset", methods=["POST"])
def reset_chat():
    """Reset the chat session."""
    gemini.reset_chat()
    return jsonify({"status": "success", "message": "Chat history cleared."})


@app.route("/api/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify(
        {
            "status": "healthy",
            "assistant": Config.NOVA_NAME,
            "timestamp": datetime.datetime.now().isoformat(),
        }
    )


if __name__ == "__main__":
    print(f"\n{'='*60}")
    print(f"  [*] {Config.NOVA_NAME} AI Virtual Assistant")
    print(f"  [>] Running at: http://127.0.0.1:5000")
    print(f"  [>] Voice commands supported in Chrome/Edge")
    print(f"{'='*60}\n")
    app.run(debug=Config.DEBUG, host="127.0.0.1", port=5000)
