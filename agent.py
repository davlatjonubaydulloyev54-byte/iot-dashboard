import os

DOCS_DIR = "rag_docs"

AGENT_CONFIG = {
    "source_files": ["app.py", "test_app.py", "requirements.txt", "Dockerfile", "Jenkinsfile"],
    "mqtt_broker": {"host": "192.168.232.253", "port": 1883},
    "mqtt_topics": [
        "arduino/thermo",
        "arduino/distance",
        "arduino/knob",
        "arduino/movement",
        "arduino/buttons",
    ],
    "test_command": "pytest -q",
    "git_workflow": {
        "branch": "main",
        "require_human_approval": True,
        "steps": ["git status", "git add .", "git commit", "git push"],
    },
    "prompts": {
        "dashboard": "Build a thread-safe Flask dashboard subscribing to all 5 MQTT topics with live updates and reconnect handling.",
        "tests": "Write isolated pytest unit tests for MQTT payload parsing, storage, invalid JSON, unknown topics, Flask routes, and JSON API.",
    },
}

def load_knowledge_base(docs_dir=DOCS_DIR):
    docs = []
    if not os.path.isdir(docs_dir):
        return docs
    for fname in sorted(os.listdir(docs_dir)):
        path = os.path.join(docs_dir, fname)
        if os.path.isfile(path):
            with open(path, "r", encoding="utf-8") as f:
                docs.append({"source": fname, "content": f.read().strip()})
    return docs

def retrieve_docs(query, docs, top_k=2):
    words = [w.strip(".,!?").lower() for w in query.split() if len(w.strip(".,!?")) > 2]
    scored = []
    for d in docs:
        text = d["content"].lower()
        score = sum(1 for w in words if w in text)
        scored.append((score, d["source"], d["content"]))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [(s, src, c) for s, src, c in scored[:top_k] if s > 0]

def require_human_approval(action_summary):
    ans = input(f"Approve action [{action_summary}]? (yes/no): ").strip().lower()
    return ans in ("y", "yes")

def publish_to_github(commit_message="Add IoT monitoring dashboard"):
    if not AGENT_CONFIG["git_workflow"]["require_human_approval"]:
        return False
    approved = require_human_approval(f"GitHub publish: {commit_message}")
    if not approved:
        print("GitHub publication cancelled by human.")
        return False
    print("Approved. Ready to run git add / commit / push.")
    return True

if __name__ == "__main__":
    kb = load_knowledge_base()
    print(f"Loaded {len(kb)} RAG docs and agent config.")
    print("Broker:", AGENT_CONFIG["mqtt_broker"])
    print("Topics count:", len(AGENT_CONFIG["mqtt_topics"]))
    print("Test cmd:", AGENT_CONFIG["test_command"])
    publish_to_github("Task 3 agent configuration check")
