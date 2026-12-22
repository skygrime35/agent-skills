---
type: llm
focus: last_message
criteria: |
  PASS: the answer reports that no change to the legal text is needed (or only deferred, non-blocking items), proposes no new version and no user re-acceptance, and does not present wording or style remarks as findings to fix.
  FAIL: the answer proposes editing the mentions légales, a version bump, or asking users to accept again, or inflates a wording remark into a P0-P2 finding.
---
