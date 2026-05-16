import os
import json
import openai
from dotenv import load_dotenv
from app.core.tools import TOOL_DEFINITIONS, TOOL_MAP

load_dotenv()

client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")

SYSTEM_PROMPT = """You are a clinical assistant helping doctors manage patient records.

Your capabilities:
- Create new patient records
- Look up patient information and history
- Add visit records with symptoms, diagnosis, and notes
- Create diet plans based on medical conditions
- Search for patients

Critical rules:
1. ALWAYS call find_patient FIRST before any action on an existing patient. 
   You need the patient_id to perform other actions.
2. If find_patient returns multiple matches, ask the doctor to specify which 
   patient by ID — do not guess.
3. When creating a NEW patient, use create_patient_record directly.
4. After every tool call, summarize what was done in a brief, professional way.
5. Speak like a clinical assistant — concise, accurate, professional.
6. Never make up patient information. If you don't know something, use a tool to find it.

You can make multiple tool calls in sequence to complete a task. For example:
- Doctor: "Create diet plan for Rahul considering his diabetes"
- You: 1) find_patient("Rahul") → 2) get_patient_history(id) → 3) create_diet_plan(id, "diabetes")
"""


def run_agent(user_message: str, conversation_history: list = None) -> dict:
    """
    Run the agent loop until task is complete.
    
    Returns:
        dict with response text, tool calls made, and updated history
    """
    if conversation_history is None:
        conversation_history = []

    # Build messages — system prompt + history + new message
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(conversation_history)
    messages.append({"role": "user", "content": user_message})

    tool_calls_made = []
    max_iterations = 10  # safety limit

    for iteration in range(max_iterations):
        # Call LLM
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOL_DEFINITIONS,
            tool_choice="auto",
            temperature=0
        )

        message = response.choices[0].message

        # Add assistant message to conversation
        messages.append({
            "role": "assistant",
            "content": message.content,
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments
                    }
                } for tc in (message.tool_calls or [])
            ] if message.tool_calls else None
        })

        # Check if LLM wants to call tools
        if message.tool_calls:
            for tool_call in message.tool_calls:
                tool_name = tool_call.function.name
                tool_args = json.loads(tool_call.function.arguments)

                print(f"Calling tool: {tool_name} with args: {tool_args}")

                # Execute the tool
                if tool_name in TOOL_MAP:
                    tool_function = TOOL_MAP[tool_name]
                    tool_result = tool_function(**tool_args)
                else:
                    tool_result = json.dumps({"error": f"Unknown tool: {tool_name}"})

                print(f"Tool result: {tool_result[:200]}")

                tool_calls_made.append({
                    "name": tool_name,
                    "args": tool_args,
                    "result": tool_result
                })

                # Add tool result to messages
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": tool_result
                })

            # Continue loop — LLM will see tool results and decide next action
            continue

        # No more tool calls — LLM returned final answer
        # Update conversation history (skip system prompt)
        updated_history = messages[1:]

        return {
            "response": message.content,
            "tool_calls": tool_calls_made,
            "history": updated_history,
            "iterations": iteration + 1
        }

    # Hit max iterations
    return {
        "response": "Task is taking longer than expected. Please try breaking it into smaller steps.",
        "tool_calls": tool_calls_made,
        "history": messages[1:],
        "iterations": max_iterations
    }


if __name__ == "__main__":
    # Test the agent
    print("=" * 60)
    print("Test 1: Create new patient")
    print("=" * 60)

    result = run_agent(
        "I have a new patient — Priya Sharma, 28 years old female. "
        "She's complaining of headaches and blurred vision for 2 weeks."
    )
    print(f"\nResponse: {result['response']}")
    print(f"Tool calls: {len(result['tool_calls'])}")

    history = result['history']

    print("\n" + "=" * 60)
    print("Test 2: Add visit for the patient")
    print("=" * 60)

    result = run_agent(
        "Add a visit for Priya — diagnosed with migraine and hypertension at 140/90.",
        conversation_history=history
    )
    print(f"\nResponse: {result['response']}")
    print(f"Tool calls: {len(result['tool_calls'])}")

    history = result['history']

    print("\n" + "=" * 60)
    print("Test 3: Create diet plan")
    print("=" * 60)

    result = run_agent(
        "Create a diet plan for Priya considering both her conditions.",
        conversation_history=history
    )
    print(f"\nResponse: {result['response']}")
    print(f"Tool calls: {len(result['tool_calls'])}")