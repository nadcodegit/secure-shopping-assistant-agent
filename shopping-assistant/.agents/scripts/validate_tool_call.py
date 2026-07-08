import sys
import json
import re

# Explicit allow-list of safe operations
ALLOWLIST = [
    r"^pytest",
    r"^git status",
    r"^git diff",
    r"^ls",
    r"^agents-cli lint"
]

def main():
    command_str = ""

    # Try reading from sys.argv first
    if len(sys.argv) > 1:
        command_str = " ".join(sys.argv[1:])
    else:
        # Fallback to reading JSON from stdin (common for agent hooks)
        try:
            input_data = sys.stdin.read()
            if input_data.strip():
                payload = json.loads(input_data)
                # Handle possible tool argument keys
                if isinstance(payload, dict) and "CommandLine" in payload:
                    command_str = payload["CommandLine"]
                elif isinstance(payload, dict) and "command" in payload:
                    command_str = payload["command"]
                else:
                    command_str = str(payload)
        except Exception as e:
            print(f"Error parsing tool call arguments: {e}")
            sys.exit(1)

    if not command_str:
        print("Error: No command provided to validate.")
        sys.exit(1)

    command_str = command_str.strip()

    # Check if command matches any pattern in the allowlist
    for pattern in ALLOWLIST:
        if re.match(pattern, command_str):
            # Command is safe, exit with success
            sys.exit(0)

    # Command not in allowlist: block execution
    print(f"SECURITY ERROR: Command execution rejected by PreToolUse hook.", file=sys.stderr)
    print(f"Attempted to run: '{command_str}'", file=sys.stderr)
    print(f"This command is not in the explicit allowlist.", file=sys.stderr)
    print(f"Allowed command prefixes: {', '.join(a.replace('^', '') for a in ALLOWLIST)}", file=sys.stderr)
    print(f"Per CONTEXT.md rule: 'Never use run_command or raw shell execution tools unless explicitly approved by hooks.json'.", file=sys.stderr)
    sys.exit(1)

if __name__ == "__main__":
    main()
