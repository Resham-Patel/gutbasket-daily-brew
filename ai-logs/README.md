# AI logs

I used Claude (chat app) for this whole assignment. The conversation is saved in this folder:

- `session-1-claude-chat.md`: the full conversation, copied as it happened. I did not edit it.

Key moments in the session, in order:

1. Read the assignment and planned the work.
2. Wrote `CLAUDE.md`, the first 13 KB entries, and `llm.py` for Groq.
3. `baseline.py` failed: model not found (retired Llama models). Switched to gpt-oss.
4. `baseline.py` bug: `return` inside the loop; UTF-8 error when saving results on Windows.
5. Stray `GROQ_MODEL` setting caused the old model name to come back.
6. Wrote `brewbuddy.py` (BM25 retrieval + order shortcut), tested retrieval offline, added complaint guard.
7. Ran both versions, marked answers by hand, produced the results table.
8. Simplified the code; re-ran; results changed slightly (Q7 and Q13).
9. Built Part A; redesigned the hero.
10. Wrote `AI_NOTES.md` and planned the video.