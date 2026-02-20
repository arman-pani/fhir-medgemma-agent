# FHIR Clinical Assistant

A read-only, practitioner-facing clinical assistant that uses **Model Context Protocol (MCP)** to fetch FHIR data and **MedGemma** to generate clinical summaries. The system prioritizes safety, determinism, and clarity over autonomy.

## 🎯 Overview

This application helps healthcare practitioners quickly review patient medical history by:

- Fetching structured clinical data from a FHIR server via MCP
- Generating neutral, factual summaries using MedGemma
- Enforcing read-only access and clinical safety guardrails
- Providing a simple chat interface for practitioners

**Important**: This tool does NOT diagnose, recommend treatment, or make clinical decisions. It only summarizes existing documented medical records.

## 📋 Prerequisites

Before running this application, ensure you have:

1. **Local FHIR Server** running at `http://localhost:8080/fhir` with patient data
2. **Python 3.9+** installed
3. **Hugging Face Account** with API token (free tier available)

### Verify FHIR Server

Test your FHIR server is working:

```bash
# Test Patient endpoint
curl http://localhost:8080/fhir/Patient

# Test Condition endpoint
curl http://localhost:8080/fhir/Condition
```

Both should return FHIR Bundle responses. **If these fail, fix your FHIR server before proceeding.**

## 🚀 Quick Start

### 1. Clone and Setup

```bash
cd /Users/armanpani/development/fhir-medgemma-agent

# Create Python virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

Edit `.env` file with your settings:

```bash
# FHIR Server Configuration
FHIR_SERVER_URL=http://localhost:8080/fhir

# MCP Server Configuration
MCP_SERVER_URL=http://localhost:8000

# Hugging Face Inference API Configuration
# Get your token from: https://huggingface.co/settings/tokens
HUGGINGFACE_TOKEN=your_huggingface_token_here
MEDGEMMA_MODEL=meta-llama/Llama-3.1-8B-Instruct

# Clinical Safety Parameters
DATA_TIME_WINDOW_YEARS=5
ENABLE_PII_FILTERING=true
```

### 3. Get Hugging Face Token

1. Go to [Hugging Face Settings](https://huggingface.co/settings/tokens)
2. Create a new token (read access is sufficient)
3. Update `.env` file with your token:
   ```bash
   HUGGINGFACE_TOKEN=hf_your_actual_token_here
   ```

### 4. Start MCP Server

```bash
cd /Users/armanpani/development/fhir-medgemma-agent
source venv/bin/activate
python -m uvicorn mcp.mcp_server:app --host 0.0.0.0 --port 8000
```

Leave this running in a terminal.

### 5. Run Streamlit UI (in a new terminal)

```bash
cd /Users/armanpani/development/fhir-medgemma-agent
streamlit run ui/app.py
```

The app will open in your browser at `http://localhost:8501`

## 📖 Usage

1. **Enter Patient ID**: In the sidebar, enter a valid FHIR patient ID
2. **Click "Summarize Past Medical History"**: The system will:
   - Fetch patient data from FHIR via MCP
   - Generate a clinical summary using MedGemma
   - Display the summary in the chat interface
3. **Review Summary**: The summary includes:
   - Chronic conditions
   - Past procedures
   - Medication history
   - Allergies
   - Relevant observations
   - Brief timeline

## 🏗️ Architecture

```
┌─────────────────┐
│  Streamlit UI   │
│   (ui/app.py)   │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────┐
│         Backend Layer               │
│  ┌─────────────┐  ┌──────────────┐ │
│  │ MCP Client  │  │MedGemma Client│ │
│  │             │  │              │ │
│  └──────┬──────┘  └──────┬───────┘ │
└─────────┼─────────────────┼─────────┘
          │                 │
          ▼                 ▼
  ┌──────────────┐   ┌─────────────┐
  │ MCP Server   │   │  MedGemma   │
  │  (Docker)    │   │     API     │
  └──────┬───────┘   └─────────────┘
         │
         ▼
  ┌──────────────┐
  │ FHIR Server  │
  │ (localhost)  │
  └──────────────┘
```

## 🔒 Safety & Privacy

### Read-Only Enforcement

- MCP server configured to expose ONLY: `search`, `read`, `capabilities`
- Write operations (`create`, `update`, `delete`) are **disabled**

### Data Filtering

- **Time Window**: Only fetches data from last 5 years (configurable)
- **PII Stripping**: Removes patient names, MRNs, addresses
- **Fail-Safe**: Returns empty context if MCP fails (doesn't proceed with incomplete data)

### Clinical Guardrails

- System prompt enforces: NO diagnosis, NO treatment recommendations
- Low temperature (0.3) for deterministic, factual responses
- Audit logging of all MCP tool calls

## 📁 Project Structure

```
fhir-medgemma-agent/
├── mcp/
│   ├── docker-compose.yml      # MCP server configuration
│   └── env/                    # Environment files
├── backend/
│   ├── medgemma_client.py      # MedGemma API integration
│   ├── mcp_client.py           # MCP FHIR client wrapper
│   ├── prompts.py              # LLM prompt templates
│   └── schemas.py              # Pydantic data models
├── ui/
│   └── app.py                  # Streamlit chat interface
├── .env                        # Environment configuration
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## 🧪 Testing

### Test MCP Connectivity

```bash
# Start MCP server
cd mcp && docker compose up -d

# Test endpoint
curl http://localhost:8000/mcp
```

### Test FHIR Queries

```bash
# Test patient search
curl http://localhost:8080/fhir/Patient

# Test condition search
curl http://localhost:8080/fhir/Condition
```

### Test Backend Integration

```python
from backend.mcp_client import fetch_patient_context

# Replace with actual patient ID from your FHIR server
context = fetch_patient_context('patient-123')
print(f"Conditions: {len(context.chronic_conditions)}")
print(f"Medications: {len(context.medications)}")
```

### Test UI

1. Start Streamlit: `streamlit run ui/app.py`
2. Enter a test patient ID
3. Click "Summarize Past Medical History"
4. Verify:
   - Summary appears without errors
   - No PII (names, MRNs) in output
   - Neutral clinical language
   - No diagnostic statements

## 📝 Example Patient IDs

**Note**: Replace these with actual patient IDs from your FHIR server

- `patient-001` - Patient with diabetes and hypertension
- `patient-002` - Patient with medication allergies
- `patient-003` - Patient with recent procedures

To find patient IDs in your FHIR server:

```bash
curl http://localhost:8080/fhir/Patient | jq '.entry[].resource.id'
```

## ⚠️ Known Limitations

1. **Read-Only Access**: Cannot create, update, or delete FHIR resources
2. **Time Window**: Only shows data from last 5 years (configurable)
3. **No Real-Time Updates**: Data is fetched on-demand, not live
4. **Single Patient**: Designed for one patient at a time
5. **No Clinical Decision Support**: Tool is for documentation review only
6. **MCP Server Dependency**: Requires specific MCP server image (may need adjustment)
7. **MedGemma API**: Requires valid API credentials and internet connection

## 🐛 Troubleshooting

### MCP Server Won't Start

```bash
# Check Docker logs
cd mcp
docker compose logs -f

# Verify FHIR server is accessible from Docker
docker compose exec fhir-mcp-server curl http://host.docker.internal:8080/fhir/Patient
```

### "Unable to retrieve patient data" Error

- Verify FHIR server is running: `curl http://localhost:8080/fhir/Patient`
- Check MCP server logs: `docker compose logs fhir-mcp-server`
- Verify patient ID exists in FHIR server

### "MedGemma API request failed" Error

- Check `.env` file has correct `MEDGEMMA_API_URL` and `MEDGEMMA_API_KEY`
- Verify API key is valid and not expired
- Check API rate limits

### Empty Summary / No Data

- Patient may not have data in the configured time window
- Try increasing `DATA_TIME_WINDOW_YEARS` in `.env`
- Verify patient has associated Conditions, Medications, etc. in FHIR

## 🛠️ Development

### Adding New FHIR Resources

1. Add new schema to `backend/schemas.py`
2. Add parsing method to `backend/mcp_client.py`
3. Update `fetch_patient_context()` to include new resource
4. Update prompt template in `backend/prompts.py`

### Customizing Prompts

Edit `backend/prompts.py`:

- `SYSTEM_PROMPT`: Clinical assistant behavior
- `USER_PROMPT_TEMPLATE`: Summary structure and sections

### Adjusting Safety Parameters

Edit `.env`:

- `DATA_TIME_WINDOW_YEARS`: How far back to fetch data
- `ENABLE_PII_FILTERING`: Enable/disable PII stripping

## 📄 License

This project is for educational and research purposes. Consult legal and compliance teams before using in production healthcare settings.

## 🤝 Contributing

This is a reference implementation. Adapt to your specific:

- FHIR server implementation
- MCP server configuration
- MedGemma API specifications
- Clinical workflows and requirements

## 📞 Support

For issues:

1. Check FHIR server connectivity
2. Verify MCP server logs
3. Review MedGemma API documentation
4. Check application logs in terminal

---

**⚠️ IMPORTANT DISCLAIMER**: This tool is for healthcare practitioners to review documented medical history. It does NOT diagnose conditions, recommend treatments, or make clinical decisions. Always verify information against source medical records.
