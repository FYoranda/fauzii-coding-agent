# Report audit gate

Before any security report is rated or submitted, it must pass every gate
below. One failure means the candidate is held or dropped — no submission,
no follow-up. Evidence that has not been inspected directly is treated as
unproven, never assumed.

1. **Actor trust** — Is the actor genuinely untrusted, or the owner, an
   invited team member, or an official root/admin session? Trusted-actor
   access is intended behavior.
2. **Token provenance** — Which credential issued the token, and does the
   result follow the token or the request parameter? Cross-swap A/B with
   two of my own accounts before claiming.
3. **Boundary crossed** — Name the exact boundary and prove access beyond
   granted permissions, by a restricted caller, or into another tenant.
   A protected-path claim alone is not proof.
4. **Official alternative** — Does another official path (PTY, admin UI,
   invite flow) grant the same access? If yes, the candidate is dead.
5. **Claim-to-evidence map** — Every impact claim points at raw evidence:
   file and line, or a captured request/response. Claims without evidence
   are downgraded or removed.
6. **Strongest rejection first** — Write the triager's best rejection
   argument before rating. Rate independently, never echo the finder's
   numbers.
7. **Scope and duplicates** — Check scope, known issues, and eligibility
   against the program's official live terms before submitting.
