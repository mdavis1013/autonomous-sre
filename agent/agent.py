import os
import json
import time
import docker
from collections import defaultdict
from kafka import KafkaConsumer
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from typing import TypedDict, List

load_dotenv()

# ── State ──────────────────────────────────────────────
class SREState(TypedDict):
    events: List[dict]
    failure_counts: dict
    troubled_service: str
    investigation: str
    action_taken: str
    incident_report: str

# ── Tools ──────────────────────────────────────────────
docker_client = docker.from_env()

def restart_container(service_name: str) -> str:
    try:
        containers = docker_client.containers.list()
        for container in containers:
            if service_name.replace("-", "") in container.name.replace("-", ""):
                container.restart()
                return f"Successfully restarted {container.name}"
        return f"Could not find container for {service_name}"
    except Exception as e:
        return f"Failed to restart: {e}"

def get_recent_logs(service_name: str) -> str:
    try:
        containers = docker_client.containers.list()
        for container in containers:
            if service_name.replace("-", "") in container.name.replace("-", ""):
                logs = container.logs(tail=20).decode("utf-8")
                return logs
        return "No logs found"
    except Exception as e:
        return f"Failed to get logs: {e}"

# ── LLM ────────────────────────────────────────────────
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# ── Nodes ──────────────────────────────────────────────
def monitor(state: SREState) -> SREState:
    print("\n👁️  MONITOR: Checking Kafka stream...")
    failure_counts = defaultdict(int)
    
    for event in state["events"]:
        if "failed" in event.get("event", ""):
            failure_counts[event["service"]] += 1
    
    troubled = ""
    for service, count in failure_counts.items():
        if count >= 2:
            troubled = service
            print(f"🚨 Detected {count} failures in {service}")
    
    return {**state, "failure_counts": dict(failure_counts), "troubled_service": troubled}

def investigate(state: SREState) -> SREState:
    service = state["troubled_service"]
    if not service:
        return {**state, "investigation": "No issues detected."}
    
    print(f"\n🔍 INVESTIGATE: Pulling logs for {service}...")
    logs = get_recent_logs(service)
    
    prompt = f"""You are an SRE analyzing a failing microservice.
Service: {service}
Failure count: {state['failure_counts'].get(service, 0)}
Recent logs:
{logs}

Summarize what's wrong in 2-3 sentences."""
    
    response = llm.invoke(prompt)
    investigation = response.content
    print(f"📋 Investigation: {investigation}")
    
    return {**state, "investigation": investigation}

def act(state: SREState) -> SREState:
    service = state["troubled_service"]
    if not service:
        return {**state, "action_taken": "No action needed."}
    
    print(f"\n⚡ ACT: Restarting {service}...")
    result = restart_container(service)
    print(f"✅ {result}")
    
    return {**state, "action_taken": result}

def report(state: SREState) -> SREState:
    print("\n📝 REPORT: Writing incident report...")
    
    prompt = f"""Write a concise incident report with these sections:
- What happened
- Root cause
- Action taken
- Prevention recommendation

Facts:
- Troubled service: {state['troubled_service'] or 'None'}
- Failure counts: {state['failure_counts']}
- Investigation: {state['investigation']}
- Action taken: {state['action_taken']}"""
    
    response = llm.invoke(prompt)
    report_text = response.content
    
    print("\n" + "="*50)
    print("INCIDENT REPORT")
    print("="*50)
    print(report_text)
    print("="*50)

    # Send to dashboard
    try:
        import httpx
        httpx.post("http://localhost:8080/incident", json={
            "troubled_service": state["troubled_service"],
            "incident_report": report_text,
            "failure_counts": state["failure_counts"]
        })
        print("📊 Incident sent to dashboard!")
    except Exception as e:
        print(f"Could not send to dashboard: {e}")
    
    return {**state, "incident_report": report_text}
def should_act(state: SREState) -> str:
    return "act" if state["troubled_service"] else "report"

# ── Graph ──────────────────────────────────────────────
graph = StateGraph(SREState)
graph.add_node("monitor", monitor)
graph.add_node("investigate", investigate)
graph.add_node("act", act)
graph.add_node("report", report)

graph.set_entry_point("monitor")
graph.add_edge("monitor", "investigate")
graph.add_conditional_edges("investigate", should_act, {"act": "act", "report": "report"})
graph.add_edge("act", "report")
graph.add_edge("report", END)

sre_agent = graph.compile()

# ── Kafka Consumer Loop ─────────────────────────────────
def run():
    print("🤖 Autonomous SRE Agent starting...")
    
    consumer = None
    for i in range(10):
        try:
            consumer = KafkaConsumer(
                "service-events",
                bootstrap_servers="localhost:9093",
                value_deserializer=lambda m: json.loads(m.decode("utf-8")),
                auto_offset_reset="latest",
                consumer_timeout_ms=10000
            )
            print("📡 Connected to Kafka!")
            break
        except Exception as e:
            print(f"Kafka not ready, retrying ({i+1}/10)...")
            time.sleep(3)
    
    if not consumer:
        print("❌ Could not connect to Kafka after 10 retries. Is docker compose running?")
        return

    print("📡 Listening to Kafka stream... (will analyze every 30 seconds)\n")
    
    while True:
        events = []
        print("⏳ Collecting events for 30 seconds...")
        start = time.time()
        
        for message in consumer:
            events.append(message.value)
            print(f"  📨 {message.value}")
            if time.time() - start > 30:
                break
        
        if events:
            print(f"\n🧠 Running SRE analysis on {len(events)} events...")
            initial_state = SREState(
                events=events,
                failure_counts={},
                troubled_service="",
                investigation="",
                action_taken="",
                incident_report=""
            )
            sre_agent.invoke(initial_state)
        else:
            print("No events received, waiting...")
        
        time.sleep(5)

if __name__ == "__main__":
    run()