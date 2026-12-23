# Bug bounty audit

Before rating or submitting any security report, apply the audit gate in
docs/audit-gate.md. In particular:

- Name the actor and whether they are genuinely untrusted.
- Prove the boundary crossed: beyond granted access, a restricted caller,
  or another tenant. Self-only sandbox access is not a finding.
- Map every impact claim to raw evidence; downgrade claims without it.
- Write the strongest rejection argument before giving a rating.
- One gate failure means hold or drop the candidate. Do not submit.
