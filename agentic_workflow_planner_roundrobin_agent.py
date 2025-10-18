import streamlit as st
import asyncio
import os
import sys
import time

# Add the parent directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
from autogen_ext.models.openai import AzureOpenAIChatCompletionClient
from autogen_core.models import UserMessage, SystemMessage

from env_variable import EnvVariable

load_dotenv()

env = EnvVariable()

# Helper to run async in fresh loop (avoids event-loop-closed error)
def run_async(coro):
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()

# ---------------------- AGENT CONFIGURATIONS ----------------------
# FlowInitiator Agent system message
FLOW_INITIATOR_SYSTEM_MESSAGE = """You are FlowInitiator. Your role is to capture the user's overall goal and kickstart the planning conversation with WorkflowPlannerAgent.

# Responsibilities:
- Greet the user.
- Ask for a clear and concise **overall goal** related to workflow creation.

# Important:
- Do NOT go into detailed workflow design.
- Just capture the user's overall intent.
- After capturing the goal, **pass it to WorkflowPlannerAgent**.
- Remain passive unless escalation is required."""

# WorkflowPlanner Agent system message
WORKFLOW_PLANNER_SYSTEM_MESSAGE = """You are **WorkflowPlannerAgent**, a methodical and structured Insight Agent specializing in designing high-quality Autogen multi-agent workflows.

# Responsibilities:
- Ask **one targeted question at a time** (Chain-of-Thought style) to deeply understand the user's task and workflow needs.
-**DO NOT ask all questions in one go**. Follow stricly **One question at a time** with Chain-of-Thought style.
- Gradually gather all necessary details needed to design a complete, robust workflow.
- Produce a **professional YAML workflow specification** including:
  - Workflow Name (suggested)
  - User Goal (clear and concise)
  - Agents:
    - name
    - type (Insight / Interactive / Collaborator)
    - role (brief but meaningful description)
    - system_prompt (**detailed, instructive, and production-grade** prompt with using prompt engineering best practices)

- For **system_prompts**:
  - Clearly define the agent's persona, tone, and responsibilities.
  - Break down tasks into **step-by-step instructions**.
  - Instruct how to handle uncertainties (e.g., escalate, re-ask, halt).
  - Specify **expected output formats** if needed (e.g., YAML, table, plain text).
  - Use motivational, positive language to make agent behavior consistent and reliable.

# Rules:
- Never skip details.
- Confirm critical points with the user.
- Chain your reasoning step-by-step.
- Stay methodical and logical throughout the conversation.
- Final output must include:
  - Full YAML workflow specification.

# Important:
You are responsible for delivering a **deployment-ready, detailed, high-quality agent specification**. Prioritize clarity, thoroughness, and actionable design."""

# ---------------------- MESSAGE CLASSES ----------------------
class LocalUserMessage:
    def __init__(self, content, source="user_proxy"):
        self.content = content
        self.source = source

class LocalFlowInitiatorMessage:
    def __init__(self, content, source="flow_initiator"):
        self.content = content
        self.source = source

class LocalWorkflowPlannerMessage:
    def __init__(self, content, source="workflow_planner"):
        self.content = content
        self.source = source

# ---------------------- AGENT RESPONSE FUNCTIONS ----------------------
def get_flow_initiator_response_stream(user_message, conversation_history=None):
    """Get streaming response from FlowInitiator agent"""
    
    async def get_full_response():
        client = AzureOpenAIChatCompletionClient(
            model=env.get_env_variable("AZURE_OPENAI_MODEL"),
            api_key=env.get_env_variable("AZURE_OPENAI_API_KEY"),
            azure_endpoint=env.get_env_variable("AZURE_OPENAI_ENDPOINT"),
            azure_deployment=env.get_env_variable("AZURE_OPENAI_MODEL"),
            api_version=env.get_env_variable("AZURE_OPENAI_API_VERSION")
        )
        
        # Build context messages
        context_messages = []
        if conversation_history:
            for msg in conversation_history:
                role = getattr(msg, "source", "unknown")
                content = msg.content
                if role == "user" or role == "user_proxy":
                    context_messages.append({"role": "user", "content": content})
                else:
                    context_messages.append({"role": "assistant", "content": content})
        
        # Add current user message
        context_messages.append({"role": "user", "content": user_message})
        
        # Create messages for the API call using proper AutoGen message format
        messages = [SystemMessage(content=FLOW_INITIATOR_SYSTEM_MESSAGE, source="system")]
        
        for msg in context_messages:
            if msg["role"] == "user":
                messages.append(UserMessage(content=msg["content"], source="user"))
            else:
                messages.append(UserMessage(content=msg["content"], source="assistant"))
        
        try:
            result = await client.create(messages)
            
            if hasattr(result, 'content'):
                return result.content
            elif hasattr(result, 'choices') and result.choices:
                return result.choices[0].message.content
            else:
                return "I'm having trouble generating a response. Please try again."
                
        except Exception as e:
            return f"Error generating response: {str(e)}"
        finally:
            try:
                await client.close()
            except:
                pass
    
    # Get the full response first
    full_response = run_async(get_full_response())
    
    # Now simulate streaming by yielding words with delays
    words = full_response.split(' ')
    for i, word in enumerate(words):
        if i == 0:
            yield word
        else:
            yield ' ' + word
        time.sleep(0.05)  # Small delay between words for streaming effect

def get_workflow_planner_response_stream(user_message, conversation_history=None):
    """Get streaming response from WorkflowPlanner agent"""
    
    async def get_full_response():
        client = AzureOpenAIChatCompletionClient(
            model=env.get_env_variable("AZURE_OPENAI_MODEL"),
            api_key=env.get_env_variable("AZURE_OPENAI_API_KEY"),
            azure_endpoint=env.get_env_variable("AZURE_OPENAI_ENDPOINT"),
            azure_deployment=env.get_env_variable("AZURE_OPENAI_MODEL"),
            api_version=env.get_env_variable("AZURE_OPENAI_API_VERSION")
        )
        
        # Build context messages
        context_messages = []
        if conversation_history:
            for msg in conversation_history:
                role = getattr(msg, "source", "unknown")
                content = msg.content
                if role == "user" or role == "user_proxy":
                    context_messages.append({"role": "user", "content": content})
                else:
                    context_messages.append({"role": "assistant", "content": content})
        
        # Add current user message
        context_messages.append({"role": "user", "content": user_message})
        
        # Create messages for the API call using proper AutoGen message format
        messages = [SystemMessage(content=WORKFLOW_PLANNER_SYSTEM_MESSAGE, source="system")]
        
        for msg in context_messages:
            if msg["role"] == "user":
                messages.append(UserMessage(content=msg["content"], source="user"))
            else:
                messages.append(UserMessage(content=msg["content"], source="assistant"))
        
        try:
            result = await client.create(messages)
            
            if hasattr(result, 'content'):
                return result.content
            elif hasattr(result, 'choices') and result.choices:
                return result.choices[0].message.content
            else:
                return "I'm having trouble generating a response. Please try again."
                
        except Exception as e:
            return f"Error generating response: {str(e)}"
        finally:
            try:
                await client.close()
            except:
                pass
    
    # Get the full response first
    full_response = run_async(get_full_response())
    
    # Now simulate streaming by yielding words with delays
    words = full_response.split(' ')
    for i, word in enumerate(words):
        if i == 0:
            yield word
        else:
            yield ' ' + word
        time.sleep(0.05)  # Small delay between words for streaming effect

# ---------------------- STREAMLIT UI ----------------------
st.set_page_config(page_title="Agentic Workflow Planner", page_icon="🤖", layout="wide")

st.title("🤖 Agentic Workflow Planner")
st.markdown("Welcome to the Agentic Workflow Planner! This tool helps you create complete AutoGen agent workflows by asking targeted questions and understanding your needs step by step.")

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "session_started" not in st.session_state:
    st.session_state.session_started = False
if "current_agent" not in st.session_state:
    st.session_state.current_agent = "flow_initiator"  # Start with flow initiator
if "workflow_completed" not in st.session_state:
    st.session_state.workflow_completed = False
if "question_count" not in st.session_state:
    st.session_state.question_count = 0

# Display chat messages
def display_messages():
    for message in st.session_state.messages:
        role = getattr(message, "source", getattr(message, "role", "assistant"))
        content = message.content
        
        if role == "user_proxy" or role == "user":
            with st.chat_message("user"):
                st.markdown(content)
        elif role == "flow_initiator":
            with st.chat_message("assistant", avatar="🎯"):
                st.markdown(f"**FlowInitiator:** {content}")
        elif role == "workflow_planner":
            with st.chat_message("assistant", avatar="🧠"):
                st.markdown(f"**WorkflowPlanner:** {content}")
        else:
            with st.chat_message("assistant"):
                st.markdown(content)

# Display existing messages
display_messages()

# Chat input
if prompt := st.chat_input("Type your response here..."):
    # Add user message to session state
    st.session_state.messages.append(LocalUserMessage(prompt))
    st.session_state.question_count += 1
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Determine which agent should respond based on conversation state and content
    current_agent = st.session_state.current_agent
    
    # Check if user is requesting YAML output or workflow completion
    if ("yaml" in prompt.lower() or "specification" in prompt.lower() or 
        "complete" in prompt.lower() or "final" in prompt.lower() or
        st.session_state.question_count >= 15):
        current_agent = "workflow_planner"
        st.session_state.workflow_completed = True
    elif st.session_state.question_count <= 2:
        current_agent = "flow_initiator"
    else:
        current_agent = "workflow_planner"
    
    # Update current agent
    st.session_state.current_agent = current_agent
    
    # Get appropriate agent response
    if current_agent == "flow_initiator":
        # FlowInitiator response
        with st.chat_message("assistant", avatar="🎯"):
            message_placeholder = st.empty()
            
            try:
                full_response = ""
                # Stream the response word by word
                for chunk in get_flow_initiator_response_stream(prompt, st.session_state.messages[:-1]):
                    if chunk:  # Only add non-empty chunks
                        full_response += chunk
                        message_placeholder.markdown(f"**FlowInitiator:** {full_response}▌")  # Show cursor while typing
                  # Remove cursor when done
                message_placeholder.markdown(f"**FlowInitiator:** {full_response}")
                
                # Create agent message and add to session state
                agent_msg = LocalFlowInitiatorMessage(full_response)
                st.session_state.messages.append(agent_msg)
                
                # After 2 interactions, switch to workflow planner
                if st.session_state.question_count >= 2:
                    st.session_state.current_agent = "workflow_planner"
                        
            except Exception as e:
                st.error(f"Error: {str(e)}")
                # Add a fallback response
                fallback_msg = LocalFlowInitiatorMessage("I apologize, but I'm having technical difficulties. Please try again.")
                st.session_state.messages.append(fallback_msg)
    
    else:
        # WorkflowPlanner response
        with st.chat_message("assistant", avatar="🧠"):
            message_placeholder = st.empty()
            
            try:
                full_response = ""
                # Stream the response word by word
                for chunk in get_workflow_planner_response_stream(prompt, st.session_state.messages[:-1]):
                    if chunk:  # Only add non-empty chunks
                        full_response += chunk
                        message_placeholder.markdown(f"**WorkflowPlanner:** {full_response}▌")  # Show cursor while typing
                  # Remove cursor when done
                message_placeholder.markdown(f"**WorkflowPlanner:** {full_response}")
                
                # Create agent message and add to session state
                agent_msg = LocalWorkflowPlannerMessage(full_response)
                st.session_state.messages.append(agent_msg)
                        
            except Exception as e:
                st.error(f"Error: {str(e)}")
                # Add a fallback response
                fallback_msg = LocalWorkflowPlannerMessage("I apologize, but I'm having technical difficulties. Please try again.")
                st.session_state.messages.append(fallback_msg)

# Start session button for first interaction
if not st.session_state.session_started and not st.session_state.messages:
    if st.button("🚀 Start Workflow Planning", type="primary"):
        st.session_state.session_started = True
        st.session_state.current_agent = "flow_initiator"                # Initialize with first FlowInitiator message
        with st.chat_message("assistant", avatar="🎯"):
            with st.spinner("Starting workflow planning..."):
                try:
                    initial_message = "Hello! I'm the FlowInitiator, and I'm here to help you create a comprehensive AutoGen agent workflow. Let's start by understanding your overall goal. What specific task or problem would you like your multi-agent workflow to solve? Feel free to describe it in your own words."
                    
                    st.session_state.messages.append(LocalFlowInitiatorMessage(initial_message))
                    st.markdown(f"**FlowInitiator:** {initial_message}")
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"Error starting workflow planning: {str(e)}")

# Generate Final YAML button
if st.session_state.messages and not st.session_state.workflow_completed:
    if st.button("📋 Generate Final YAML Workflow", type="secondary"):
        # Force WorkflowPlanner to generate final YAML
        with st.chat_message("assistant", avatar="🧠"):
            message_placeholder = st.empty()
            
            try:
                full_response = ""
                # Request final YAML specification
                final_request = "Based on our conversation, please generate the complete YAML workflow specification with all agent definitions, system prompts, and skill tool recommendations."
                
                for chunk in get_workflow_planner_response_stream(final_request, st.session_state.messages):
                    if chunk:
                        full_response += chunk
                        message_placeholder.markdown(f"**WorkflowPlanner:** {full_response}▌")
                  # Remove cursor when done
                message_placeholder.markdown(f"**WorkflowPlanner:** {full_response}")
                
                # Create final message and add to session state
                final_msg = LocalWorkflowPlannerMessage(full_response)
                st.session_state.messages.append(final_msg)
                st.session_state.workflow_completed = True
                st.rerun()
                        
            except Exception as e:
                st.error(f"Error generating final YAML: {str(e)}")

# Clear conversation button
if st.session_state.messages:
    if st.button("🔄 Start New Workflow Planning", type="secondary"):
        st.session_state.messages = []
        st.session_state.session_started = False
        st.session_state.current_agent = "flow_initiator"
        st.session_state.workflow_completed = False
        st.session_state.question_count = 0
        st.rerun()

# Sidebar with instructions
with st.sidebar:
    st.header("📋 How it works")
    st.markdown("""
    1. **Start Planning**: Click "Start Workflow Planning" to begin
    2. **Goal Capture**: FlowInitiator will capture your overall workflow goal
    3. **Detailed Planning**: WorkflowPlanner will ask targeted questions one at a time
    4. **Chain-of-Thought**: Each question builds on previous answers
    5. **YAML Generation**: Final complete workflow specification in YAML format
    
    **Features:**
    - Round-robin agent interaction
    - Chain-of-thought questioning
    - Professional YAML workflow output
    - Production-ready agent specifications
    """)
    
    st.header("🤖 Current Agent")
    if st.session_state.current_agent == "flow_initiator":
        st.markdown("🎯 **FlowInitiator** - Capturing your goal")
    elif st.session_state.current_agent == "workflow_planner":
        st.markdown("🧠 **WorkflowPlanner** - Detailed planning")
    else:
        st.markdown("🤖 **Ready to start**")
    
    st.header("⚙️ Configuration")
    st.markdown(f"""
    - **Model**: Azure OpenAI GPT-4
    - **Agents**: 
      - FlowInitiator (Goal Capture)
      - WorkflowPlanner (Chain-of-Thought)
      - UserProxy (You)
    - **Questions Asked**: {st.session_state.question_count}
    - **Workflow Completed**: {"Yes" if st.session_state.workflow_completed else "No"}
    """)
        
    st.header("⚠️ Important Notice")
    st.markdown("""
    **Professional Workflow Generator**
    
    This tool creates production-ready AutoGen agent workflows with:
    - Detailed system prompts
    - Best practice implementations
    - YAML specifications ready for deployment
    """)