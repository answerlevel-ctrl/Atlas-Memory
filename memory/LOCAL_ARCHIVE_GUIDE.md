# Local conversation archive

This is a local-first archive for a user's own ChatGPT data export. It does not upload raw conversations to GitHub or any hosted service.

## Import ChatGPT history

1. In ChatGPT, request a data export from Settings → Data Controls → Export Data.
2. Extract the ZIP locally.
3. Locate \`conversations.json\`.
4. Run:

\`\`\`bash
python scripts/chat_archive.py import /path/to/conversations.json
\`\`\`

The database is created at \`~/.atlas-memory/archive.sqlite3\` by default.

## Search

\`\`\`bash
python scripts/chat_archive.py search "Atlas memory project"
\`\`\`

Use \`--db /path/to/archive.sqlite3\` to select another database.

## Design and limitations

- SQLite stores normalized messages and conversation metadata.
- FTS5 provides local full-text retrieval; no API key, cloud database, or paid service is required.
- Original message JSON is retained in the local database for provenance.
- Re-import is idempotent for message IDs.
- This first version does not create embeddings or infer facts automatically. It is a dependable raw-history foundation; semantic retrieval and fact reconciliation are separate next stages.
- The GitHub repository stores code and synthetic tests only, never the personal archive.
