# 🤖 Agentic Workflow Planner

An intelligent **AutoGen multi-agent workflow generator** that helps you design, plan, and create production-ready agent workflows through an interactive conversation interface.

## 📖 Overview

The Agentic Workflow Planner is a Streamlit-based application that uses a round-robin agent system to help you create comprehensive AutoGen agent workflows. The system employs two specialized AI agents:

- **🎯 FlowInitiator**: Captures your overall goal and kickstarts the planning process
- **🧠 WorkflowPlanner**: Conducts detailed Chain-of-Thought questioning to design complete workflows

### Key Features

- **Interactive Planning**: Step-by-step workflow design through targeted questions
- **Chain-of-Thought Approach**: One question at a time for thorough understanding
- **Production-Ready Output**: Generates complete YAML workflow specifications
- **Professional Agent Definitions**: Detailed system prompts with best practices
- **Real-time Streaming**: Live response generation with typing indicators
- **Azure OpenAI Integration**: Powered by GPT-4 for intelligent conversations

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Azure OpenAI account with GPT-4 access
- Git (for cloning the repository)

### Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd Agentic-workflow-planner
   ```

2. **Create and activate a virtual environment:**
   ```bash
   # Create virtual environment
   python -m venv .venv

   # Activate virtual environment (Windows)
   .venv\Scripts\activate

   # Activate virtual environment (macOS/Linux)
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Configuration:**
   ```bash
   # Copy the example environment file
   copy .env.example .env
   
   # Edit .env file with your Azure OpenAI credentials
   # Use your preferred text editor (notepad, VS Code, etc.)
   notepad .env
   ```

5. **Configure your `.env` file with the following variables:**
   ```env
   AZURE_OPENAI_API_KEY=your_azure_openai_api_key_here
   AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
   AZURE_OPENAI_API_VERSION=2024-12-01-preview
   AZURE_OPENAI_MODEL=gpt-4o
   AZURE_DEPLOYMENT_NAME=gpt-4o
   ```

## 🏃‍♂️ Running the Application

### Start the Streamlit Application

```bash
streamlit run agentic_workflow_planner_roundrobin_agent.py
```

The application will automatically open in your default web browser at `http://localhost:8501`

### Alternative Running Methods

If you prefer to specify the port:
```bash
streamlit run agentic_workflow_planner_roundrobin_agent.py --server.port 8501
```

To run on a different port:
```bash
streamlit run agentic_workflow_planner_roundrobin_agent.py --server.port 8080
```

## 🎯 How to Use

1. **Start Planning**: Click "🚀 Start Workflow Planning" to begin
2. **Describe Your Goal**: Tell the FlowInitiator about your workflow objective
3. **Answer Questions**: Respond to WorkflowPlanner's targeted questions one by one
4. **Refine Details**: Provide additional context as requested
5. **Generate YAML**: Get your complete workflow specification in YAML format


## 🛠️ Project Structure

```
Agentic-workflow-planner/
├── agentic_workflow_planner_roundrobin_agent.py  # Main Streamlit application
├── env_variable.py                               # Environment variable handler
├── requirements.txt                              # Python dependencies
├── .env.example                                  # Environment template
├── .env                                          # Your configuration (create this)
└── README.md                                     # This file
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `AZURE_OPENAI_API_KEY` | Your Azure OpenAI API key | `abc123...` |
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI endpoint URL | `https://your-resource.openai.azure.com/` |
| `AZURE_OPENAI_API_VERSION` | API version | `2024-12-01-preview` |
| `AZURE_OPENAI_MODEL` | Model name | `gpt-4o` |
| `AZURE_DEPLOYMENT_NAME` | Deployment name | `gpt-4o` |

## 🏗️ Architecture

The application uses a round-robin agent system:

1. **FlowInitiator Agent**:
   - Captures overall workflow goals
   - Provides initial guidance
   - Hands off to WorkflowPlanner

2. **WorkflowPlanner Agent**:
   - Conducts detailed planning sessions
   - Asks Chain-of-Thought questions
   - Generates final YAML specifications

3. **User Proxy**:
   - Represents the human user
   - Provides input and feedback
   - Guides the conversation flow

## 📊 Output Format

The system generates professional YAML workflow specifications including:

- **Workflow Metadata**: Name, description, version
- **Agent Definitions**: Name, type, role, system prompts
- **System Prompts**: Detailed, production-ready prompts with best practices
- **Configuration**: Runtime parameters and settings

## 🐛 Troubleshooting

### Common Issues

1. **Azure OpenAI Connection Errors**:
   - Verify your API key and endpoint
   - Check your Azure resource is active
   - Ensure the model deployment exists

2. **Environment Variable Issues**:
   - Make sure `.env` file exists in the root directory
   - Check variable names match exactly
   - Verify no extra spaces or quotes

3. **Port Conflicts**:
   - Use `--server.port` flag to specify different port
   - Check if port 8501 is already in use

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

**Built with ❤️ using Streamlit, AutoGen, and Azure OpenAI**