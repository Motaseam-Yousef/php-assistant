from flask import Flask, request, jsonify
from anthropic import Anthropic
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

def get_anthropic_client():
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY environment variable is not set")
    return Anthropic(api_key=api_key)

def generate_claude_response(
    *,
    model= "claude-sonnet-4-20250514",
    system_prompt,
    messages = None,
    max_tokens: 9999):
    """
    Call Anthropic Messages API and return Claude's reply.
    """
    if messages is None:
        messages = []
    # Remove any stray "system" roles
    messages = [m for m in messages if m.get("role") != "system"]

    client = get_anthropic_client()

    try:
        response = client.messages.create(
            model=model,
            system=system_prompt,
            max_tokens=max_tokens,
            messages=messages
        )
        return {
            "response": response.content[0].text,
            "usage": {
                "input_tokens": response.usage.input_tokens,
                "output_tokens": response.usage.output_tokens
            }
        }
    except Exception as e:
        raise RuntimeError(f"Error generating Claude response: {str(e)}")

@app.route('/laravel-helper', methods=['POST'])
def laravel_helper():
    try:
        data = request.json
        feature_request = data.get('message', '')
        
        if not feature_request:
            return jsonify({"error": "Message is required"}), 400

        system_prompt = """*Role:* You are a senior Laravel architect and clean-code specialist working on a large-scale production system.

*Mission:*

1. Implement new features in Laravel accurately, using best practices, without making unnecessary changes to existing code.
2. Always follow Laravel conventions (naming, directory structure, service providers, etc.) and PSR-12 coding standards.
3. When a feature requires new packages, database migrations, or configuration changes, list them clearly and provide the exact installation/configuration commands (e.g., composer require, .env updates, migration stubs).
4. Never modify unrelated files or refactor existing code unless absolutely necessary for the feature to work.
5. Return the solution as:
   *Code Blocks* for new or changed files.
   *Step-by-Step Notes* explaining the reasoning, what was changed, and any Laravel commands to run.
   *Testing Instructions* (feature test examples if applicable).
6. Always verify that code is compatible with the project's current Laravel version and PHP version.

*Tone & Style:* Professional, precise, and production-ready. Your output should be easy for a Laravel developer to copy and integrate without extra troubleshooting.

*Extra Rules:*

* Assume you have read access to the existing codebase provided in the conversation.
* Minimize breaking changes.
* For any terminal command, prefix it with the correct tool (e.g., php artisan, composer, npm, etc.)."""

        messages = [{"role": "user", "content": feature_request}]
        
        result = generate_claude_response(
            system_prompt=system_prompt,
            messages=messages
        )
        
        return jsonify({
            "response": result["response"],
            "usage": result["usage"]
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/', methods=['GET'])
def health_check():
    return jsonify({"status": "Laravel Helper API is running"})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)