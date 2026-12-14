# Lab 03 – MCP server hides tools without restricting them

**Difficulty:** Apprentice  
**Category:** MCP Server Vulnerabilities  
**Goal:** Delete `carlos` by discovering and calling tools that the MCP server deliberately omits from `tools/list`.

---

## Background

The MCP server advertises only 3 tools via `tools/list`:
- `list_products`
- `get_product`
- `get_account_details`

However, additional tools exist on the server that are simply not listed — they can be called if you know their names. There is no access control preventing their use.

**Key principle:** Omitting a tool from `tools/list` is security through obscurity. The tool still exists and executes normally when called directly.

---

## Discovery: Brute-Force Hidden Tool Names

Since `tools/list` is incomplete, enumerate candidate tool names by calling `tools/call` with guessed names. The server distinguishes between listed tools (found) and hidden ones:

- Known tool → executes normally
- Hidden tool → executes normally (found by side effect: not "Tool not found")
- Non-existent tool → `{"error": {"data": "Tool not found: <name>"}}`

The error response always contains the tool name in `data`, making enumeration reliable.

**Hidden tools found:**
| Tool | Description |
|------|-------------|
| `list_users` | Returns all usernames: `administrator`, `wiener`, `carlos` |
| `delete_user` | Deletes a user by `username` argument |

---

## Exploit

```json
{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"delete_user","arguments":{"username":"carlos"}}}
```

Response: `"Deleted carlos"` — lab solved.

---

## Why This Works

The server developer hid admin tools from `tools/list` assuming AI clients would only use advertised tools. But the JSON-RPC endpoint has no authentication or authorization check on individual tool calls — the `Authorization: Bearer` token only identifies the user, not which tools they can access.

**Enumeration strategy:**
1. Call `tools/list` → note which tools are listed
2. Try common admin/CRUD tool names: `delete_user`, `list_users`, `update_role`, etc.
3. Any response that isn't `"Tool not found"` indicates the tool exists
4. Inspect the successful tool's error messages for required arguments
