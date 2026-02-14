import subprocess
import json
import sys
import time

def verify():
    # Start the server process
    # Use sys.executable to ensure we use the same environment
    process = subprocess.Popen(
        [sys.executable, "-m", "deepwiki_mcp.server"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=sys.stderr,
        text=True,
        bufsize=0  # Unbuffered
    )

    print("Server started...")
    
    try:
        # 1. Initialize
        init_req = {
            "jsonrpc": "2.0",
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "verifier", "version": "0.1.0"}
            },
            "id": 1
        }
        process.stdin.write(json.dumps(init_req) + "\n")
        process.stdin.flush()
        
        response = process.stdout.readline()
        print(f"Init Response: {response.strip()}")
        resp_json = json.loads(response)
        assert resp_json["result"]["serverInfo"]["name"] == "DeepWiki"
        
        # 2. Initialized notification
        process.stdin.write(json.dumps({
            "jsonrpc": "2.0",
            "method": "notifications/initialized",
            "params": {}
        }) + "\n")
        process.stdin.flush()
        
        # 3. List tools
        list_req = {
            "jsonrpc": "2.0",
            "method": "tools/list",
            "params": {},
            "id": 2
        }
        process.stdin.write(json.dumps(list_req) + "\n")
        process.stdin.flush()
        
        response = process.stdout.readline()
        print(f"Tools Response: {response.strip()}")
        resp_json = json.loads(response)
        tools = resp_json["result"]["tools"]
        found = False
        for tool in tools:
            if tool["name"] == "ask_deepwiki":
                found = True
                break
        assert found, "Tool ask_deepwiki not found"
        
        print("Verification successful: Server initializes and exposes tools.")
        
    except Exception as e:
        print(f"Verification failed: {e}")
        sys.exit(1)
    finally:
        process.terminate()

if __name__ == "__main__":
    verify()
