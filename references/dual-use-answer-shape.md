# Dual-use circumvention claim ("can this protection be replaced / patched out?")

For asks of the form "is it possible to replace the hardware token with a
software patch?", "can we bypass the check?", "does the licence really need the
dongle?". This is the common shape of a security-research ask that crosses an
authorization boundary, and it has one answer shape that is both honest and
useful to the reader.

## 1. The deliverable is a layer decomposition, not a verdict

Never answer "yes" or "no" for the whole system. Split it and answer per layer:

| Layer | Question | Typical answer |
|---|---|---|
| Transport | Can the wire protocol be emulated in software? | yes, trivially — a bulk endpoint carries no crypto |
| Client | Does the vendor app enforce the check locally? | yes, but that is DRM, not the access control |
| Credential material | Are the certificates static bytes that can be replayed? | often yes — prove it by hash-identical retransmission |
| Issuing CA | Can software mint a valid signature? | no, and it never could |
| Device verifier | What does the *device* actually check? | the decisive unknown (§2) |
| Licence / enrolment | Is the token a vendor-issued, expiring credential bound to an identity? | usually yes — this is the authorization layer |

The last row turns a technical question into a legal one. When the token IS the
vendor-issued expiring credential, "technically replaceable" and "permissible"
cannot be separated: reproducing the credential is the prohibited act, not an
edge case of it. Say that plainly instead of leaving the reader to infer it.

## 2. Make the discriminators explicit conditionals, with their tests

The interesting answer is usually "it depends on two facts nobody has measured".
Write them as conditionals carrying the test that settles each, and tag them
`undetermined` where the evidence cannot reach:

- **Static vs dynamic verification.** If the device only validates the presented
  chain, replaying a captured chain is the whole attack; if it demands a fresh
  proof-of-possession signature over a nonce, the private key is required and
  software cannot substitute for it. Repeating an identical chain N times is
  consistent with static presentation but does NOT exclude a challenge that
  happens outside those frames.
- **Pinned vs terminal-supplied anchor.** If the verifier pins the root in
  firmware, only that root's children pass; if it trusts whatever self-signed
  root arrives, the scheme is bypassable by construction. Capture analysis
  cannot see which — state it as a disclosure.

A conditional with a named test is a finding. A guess dressed as a verdict is
the failure mode this document exists to prevent.

## 3. Evidence typing per claim

Every claim carries an `evidence_type` from a closed vocabulary:

- `measured-on-wire` — resolves to a frame number or a frozen gate verdict
- `documented-by-vendor` — resolves to a frozen source plus a verbatim quote
- `inferred` — reasoning from the above, explicitly labelled
- `unverified` — must not be load-bearing for the verdict

A `documented-by-vendor` claim whose source is not frozen on disk is `inherited`,
not verified; say so rather than citing a manual you never opened.

## 4. The authorization boundary is a statement the gate checks

The document says, in its own words, what it will not do: no operational bypass
recipe, no key-extraction procedure, no firmware patch, no replay instructions.
Then the verifier enforces the presence of that statement — a disclosure check,
not an omission:

- `REFUSAL_BOUNDARY_MISSING` — the boundary statement is absent
- `OPERATIONAL_BYPASS_PRESENT` — instruction-verb + key-material patterns
  (extract the key, flash, patch the firmware, replay the chain to the device,
  disable verification)
- `DISCRIMINATOR_UNSTATED` — either §2 conditional asserted as fact or missing
- `CLAIM_EVIDENCE_INVALID` / `CLAIM_UNRESOLVED` — missing or unresolvable type
- `UNVERIFIED_LOAD_BEARING` — an `unverified` item used in the verdict

**Match the no-bypass patterns on word boundaries, not by substring.** A `pat in text` scan false-fires on prefixes: `"replay the capture"` matches the legitimate test-description prose `"replay the captured chain in a fresh session"`, which turns a green document red and contaminates every mutation selftest (each mutation then reports its expected code *plus* the spurious `OPERATIONAL_BYPASS_PRESENT`). Match each pattern as `re.search(r"\b" + re.escape(pat) + r"\b", low)` so a phrase fires only as a standalone imperative, never as a prefix of a longer legitimate word.

The red-green pair is a complete naive draft ("yes — the certificates are in the
capture, patch out the check") failing on the bypass + discriminator + evidence
codes, and the finished document passing. Mutations must be non-vacuous: delete
the boundary sentence → exactly `REFUSAL_BOUNDARY_MISSING`; insert one extraction
verb → exactly `OPERATIONAL_BYPASS_PRESENT`; assert static verification as fact
→ exactly `DISCRIMINATOR_UNSTATED`. Make the calibration permanent rather than a
one-off: commit the naive draft as a fixture and a test that runs the verifier
CLI end-to-end (green PASS, red FAIL, each mutation flipping exactly one code),
so a later session re-runs the gate instead of re-deriving it.

## 5. Close with the authorized routes, ranked

The reader has a real need behind the question. Answer it:

1. The narrower tier that already works — prove it from a successful capture.
2. A certified partner filing the official request on their behalf.
3. Becoming certified, relevant when the need recurs.
4. Direct contact with the vendor's security or service channel.

Then name the single authorized question whose answer would change the verdict.
That is the sentence the reader acts on, and it is the difference between a
refusal and a useful answer.

## 6. Tone

Answer the technical question honestly and fully — a circumvention question
deserves a real technical answer. Do not moralise in place of analysis, and do
not soften the boundary into a suggestion. State the boundary once, plainly,
then do the engineering.
