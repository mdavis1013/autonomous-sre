# Autonomous SRE & Chaos Simulation Mesh

An autonomous Site Reliability Engineering system that monitors a distributed microservices architecture, detects failures in real time, and self-heals — without human intervention.

## Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   User Service  │     │ Payment Service  │     │Inventory Service│
│   (Port 8000)   │────▶│   (Port 8001)   │     │   (Port 8002)   │
└────────┬────────┘     └────────┬────────┘     └────────┬────────┘
         │                       │                        │
         └───────────────────────┼────────────────────────┘
                                 ▼
                         ┌──────────────┐
                         │ Apache Kafka │
                         │ Event Stream │
                         └──────┬───────┘
                                ▼
                     ┌─────────────────────┐
                     │  Autonomous SRE     │
                     │       Agent         │
                     │  Monitor → Analyze  │
                     │  → Act → Report     │
                     └─────────────────────┘
```

## Tech Stack

- **Docker + Docker Compose** — containerized microservices
- **Apache Kafka** — real-time event streaming pipeline
- **FastAPI** — lightweight Python microservices
- **LangGraph** — agentic AI orchestration framework
- **GPT-4o-mini** — LLM for log analysis and incident reporting
- **Docker SDK** — autonomous container management

## How It Works

1. Three microservices simulate a real e-commerce backend with built-in chaos (payment failures 20%, inventory failures 10%)
2. Every event streams into Kafka in real time
3. The LangGraph agent continuously monitors the Kafka stream
4. When failures spike, the agent autonomously:
   - Pulls logs from the failing container
   - Uses GPT to analyze the root cause
   - Restarts the broken container via Docker SDK
   - Writes a full incident report

## Running Locally

### Prerequisites
- Docker Desktop
- Python 3.10+
- OpenAI API key

### Start the services

```bash
docker compose up --build
```

### Start the agent

```bash
cd agent
pip install -r requirements.txt
cp .env.example .env  # add your OpenAI API key
python agent.py
```

### Trigger chaos

```powershell
# Windows
1..20 | ForEach-Object { Invoke-WebRequest -Method POST http://localhost:8001/payment/$_ }
```

```bash
# Mac/Linux
for i in {1..20}; do curl -X POST http://localhost:8001/payment/$i; done
```

Watch the agent detect failures, investigate, restart the service, and generate an incident report — all autonomously.

## Sample Incident Report

```
What Happened:
The payment-service encountered failures while processing payments.
Error logs indicated payment gateway timeouts for multiple users.

Root Cause:
The payment-service was intermittently failing due to simulated
gateway timeouts, returning errors for ~20% of requests.

Action Taken:
autonomous-sre-payment-service-1 was successfully restarted.

Prevention Recommendation:
Implement circuit breaker pattern and retry logic with exponential
backoff to handle transient payment gateway failures gracefully.
```