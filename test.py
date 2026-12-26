from databricks.sdk import WorkspaceClient
import json
import urllib.request
import urllib.error

# --------------------------------------------------
# 1. Connect to Databricks
# --------------------------------------------------

# Uses authentication from `databricks auth login`
w = WorkspaceClient()

me = w.current_user.me()
print(f"Authenticated as: {me.user_name}")


# --------------------------------------------------
# 2. Find a SQL warehouse
# --------------------------------------------------

warehouse = next(iter(w.warehouses.list()), None)

if warehouse is None:
    raise SystemExit("No SQL warehouse available in this workspace.")

print(f"Using warehouse: {warehouse.name} ({warehouse.id})")


# --------------------------------------------------
# 3. Configure deployed agent
# --------------------------------------------------

APP_URL = (
    "https://agent-orchestator-7474644295995926."
    "aws.databricksapps.com/invocations"
)

QUESTION = "How many banks are MIGRATED so far?"

# Example:
# QUESTION = "How many banks are MIGRATED so far?"


# --------------------------------------------------
# 4. Get authentication headers
# --------------------------------------------------

# Returns a dictionary containing the Authorization header
auth_headers = w.config.authenticate()

print("Authentication headers retrieved successfully")


# --------------------------------------------------
# 5. Prepare request payload
# --------------------------------------------------

payload = {
    "input": [
        {
            "role": "user",
            "content": QUESTION
        }
    ]
}

payload_bytes = json.dumps(payload).encode("utf-8")


# --------------------------------------------------
# 6. Create HTTP request
# --------------------------------------------------

req = urllib.request.Request(
    APP_URL,
    data=payload_bytes,
    headers={
        "Content-Type": "application/json",
        "Accept": "application/json",
        **auth_headers
    },
    method="POST"
)


# --------------------------------------------------
# 7. Invoke deployed agent
# --------------------------------------------------

print(f"\nInvoking agent: {QUESTION}")

try:

    with urllib.request.urlopen(req, timeout=300) as resp:

        print("\nHTTP Status:", resp.status)
        print("Content-Type:", resp.headers.get("Content-Type"))

        raw_response = resp.read().decode(
            "utf-8",
            errors="replace"
        )

        print("\nRaw response:")
        print(raw_response[:2000])

        if not raw_response.strip():
            raise SystemExit(
                "Agent returned an empty response."
            )

        try:
            result = json.loads(raw_response)

        except json.JSONDecodeError:
            raise SystemExit(
                "Agent returned a non-JSON response. "
                "Check the raw response above."
            )

except urllib.error.HTTPError as e:

    error_body = e.read().decode(
        "utf-8",
        errors="replace"
    )

    raise SystemExit(
        f"Agent invocation failed: HTTP {e.code}\n"
        f"Response: {error_body[:1000]}"
    )

except urllib.error.URLError as e:

    raise SystemExit(
        f"Unable to connect to agent: {e.reason}"
    )


# --------------------------------------------------
# 8. Print agent response
# --------------------------------------------------

print("\nAgent response:")

if isinstance(result, dict):

    output = result.get("output", [])

    if output:

        for item in output:

            if item.get("type") == "message":

                for part in item.get("content", []):

                    if isinstance(part, dict):

                        text = part.get("text", "")

                        if text:
                            print(text)

    else:
        print(json.dumps(result, indent=2))

else:
    print(json.dumps(result, indent=2))