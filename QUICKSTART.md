# Quick Setup Guide - FHIR Clinical Assistant

## Prerequisites

- ✅ FHIR server running at `http://localhost:8080/fhir`
- ✅ Python 3.9+ installed
- ✅ Hugging Face account (free)

## 5-Minute Setup

### 1. Install Dependencies

```bash
cd /Users/armanpani/development/fhir-medgemma-agent
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Get Hugging Face Token

1. Go to: https://huggingface.co/settings/tokens
2. Click "New token"
3. Name it (e.g., "fhir-assistant")
4. Select "Read" access
5. Copy the token (starts with `hf_...`)

### 3. Configure Environment

Edit `.env` file:

```bash
HUGGINGFACE_TOKEN=hf_your_actual_token_here
```

### 4. Start MCP Server (Terminal 1)

```bash
cd /Users/armanpani/development/fhir-medgemma-agent
source venv/bin/activate
python -m uvicorn mcp.mcp_server:app --host 0.0.0.0 --port 8000
```

### 5. Start Streamlit UI (Terminal 2)

```bash
cd /Users/armanpani/development/fhir-medgemma-agent
source venv/bin/activate
streamlit run ui/app.py
```

## Test the System

### Test Backend Integration

```bash
python test_backend.py
```

### Test MedGemma

```bash
python test_medgemma.py --patient-id pat-001
```

### Test Streaming

```bash
python test_medgemma.py --patient-id pat-001 --streaming
```

## Using the UI

1. Open browser to `http://localhost:8501`
2. Enter patient ID: `pat-001`
3. Click "Summarize Past Medical History"
4. View the generated summary

## Troubleshooting

### "Hugging Face token must be configured"

- Check `.env` file has `HUGGINGFACE_TOKEN=hf_...`
- Token must start with `hf_`
- Ensure no extra spaces

### "FHIR server not accessible"

- Verify FHIR server is running: `curl http://localhost:8080/fhir/Patient`
- Check FHIR server is on port 8080

### "MCP server not responding"

- Check MCP server is running on port 8000
- Test: `curl http://localhost:8000/health`

## What's Included

✅ Custom Python MCP server (FastAPI)  
✅ FHIR data integration (6 resource types)  
✅ MedGemma AI via Hugging Face (`google/medgemma-1.5-4b-it`)  
✅ Streamlit chat UI with streaming  
✅ Clinical safety guardrails  
✅ Audit logging  
✅ PII filtering framework

## Model Information

**Model**: google/medgemma-1.5-4b-it  
**Provider**: Hugging Face Inference API  
**Cost**: Free tier available  
**Streaming**: Supported  
**Max Tokens**: 2000  
**Temperature**: 0.3 (factual, deterministic)

## Safety Features

- ❌ No diagnosis generation
- ❌ No treatment recommendations
- ❌ No data inference
- ✅ Read-only FHIR access
- ✅ Time window filtering (5 years)
- ✅ Audit logging
- ✅ PII filtering framework

## Documentation

- **README**: [README.md](file:///Users/armanpani/development/fhir-medgemma-agent/README.md)
- **Walkthrough**: See artifacts
- **Implementation Plan**: See artifacts

## Quick Commands

```bash
# Start everything (automated)
./start.sh

# Test backend only
python test_backend.py

# Test MedGemma
python test_medgemma.py

# Check MCP server
curl http://localhost:8000/health

# Check FHIR server
curl http://localhost:8080/fhir/Patient
```
