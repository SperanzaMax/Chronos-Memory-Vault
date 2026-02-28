---
name: Chronos-Memory-Vault
display_name: Chronos Semantic Sandbox
version: 1.0.0
author: Maxi & The AI Hive-Mind
category: memory
tags: ["memory", "rag", "long-term", "persistence", "context-compression"]
description: |
  Chronos Memory Vault gives the agent a persistent, semantic, long-term memory.
  Instead of carrying thousands of tokens of history in every message (which is expensive and prone to context-loss),
  this skill allows Petter to store critical facts safely and recall them instantly via RAG (brain_engine.py).
  Aegis Shield integration acts as a firewall preventing the storage of corrupted or hostile memories (Memory Poisoning).
  Also includes an external Daemon (monitor) script to summarize sessions at 3h or 60% window capacity.
requires_venv: scientific_venv
---

# SKILL: Chronos-Memory-Vault

**Welcome to Chronos Memory Vault: True Agent Persistence.**

Allows OpenClaw to form long-lasting project memories, tracking decisions and user preferences, independently of the active WhatsApp/Telegram session.

## Tool Schema
```json
{
  "tools": [
    {
      "name": "memorize_fact",
      "description": "Store a critical piece of information (preference, rule, insight) into semantic memory. Only use when there's an insight worth saving long-term across sessions.",
      "parameters": {
        "type": "object",
        "properties": {
          "topic": { "type": "string", "description": "Subject category (e.g. 'project architecture', 'user preference')." },
          "fact": { "type": "string", "description": "The exact fact to remember." },
          "importance": { "type": "number", "description": "1 to 10 scale." }
        },
        "required": ["topic", "fact"]
      }
    },
    {
      "name": "recall_context",
      "description": "Search the long-term semantic memory for previous facts or context before proceeding with complex tasks.",
      "parameters": {
        "type": "object",
        "properties": {
          "query": { "type": "string", "description": "The concept or topic you need to search for." },
          "max_results": { "type": "number", "default": 5 }
        },
        "required": ["query"]
      }
    }
  ]
}
```
