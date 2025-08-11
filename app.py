import streamlit as st
import requests
from anthropic import Anthropic
import os
from dotenv import load_dotenv

load_dotenv()

# Duplicate the same functions from main.py for standalone operation
def get_anthropic_client():
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY environment variable is not set")
    return Anthropic(api_key=api_key)

def generate_claude_response(
    *,
    model = "claude-sonnet-4-20250514",
    system_prompt,
    messages = None,
    max_tokens = 9999,
):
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

# Streamlit App
st.set_page_config(page_title="Laravel Helper", page_icon="🚀", layout="wide")

st.title("🚀 Laravel Development Assistant")
st.markdown("---")

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input with the exact message you requested
if prompt := st.chat_input("For better results, please add the code and the required changes:"):
    # Add user message to session state
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Get AI response directly using the same function
    with st.chat_message("assistant"):
        with st.spinner("Generating Laravel solution..."):
            try:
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

                messages = [{"role": "user", "content": prompt}]
                
                result = generate_claude_response(
                    system_prompt=system_prompt,
                    messages=messages
                )
                
                ai_response = result["response"]
                st.markdown(ai_response)
                
                # Add assistant response to session state
                st.session_state.messages.append({"role": "assistant", "content": ai_response})
                
                # Show usage stats
                with st.expander("Usage Stats"):
                    st.json(result.get("usage", {}))
                        
            except Exception as e:
                error_msg = f"❌ Error: {str(e)}"
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})

# Clear chat button
if st.button("🗑️ Clear Chat", type="secondary"):
    st.session_state.messages = []
    st.rerun()