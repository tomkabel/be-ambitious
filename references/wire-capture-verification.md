# Wire-capture verification (pcap/pcapng, USB and binary protocols)

For claims of the form "this capture shows X" or "the device rejected Y" where
the evidence is raw packets, not a report's prose. One frozen judge over
extracted bytes; the report is a candidate list, never the input.

## 1. Freeze the capture before reading it

- Record SHA-256, link type / encapsulation, packet count and capture span.
  Every later frame reference is meaningless against a changed file.
- Keep captures that carry device identifiers or personal data OUT of the
  repository; commit the extracted objects, the hashes and the frame map.
- Re-check the packet count with `tshark -r f -T fields -e frame.number | wc -l`
  — `capinfos` rounds ("237 k"); quote the exact number.

## 2. Calibrate the dissector's payload field — zero matches is NOT absence

- The payload field is dissector-specific: USBPcap (Windows) exposes
  `usb.capdata`; FreeBSD usbmon exposes `usb.data`. A display filter on a field
  that build does not have matches **zero frames silently**, while `-e <field>`
  errors. So an empty result reads as "the capture contains no such object"
  when the truth is "you queried the wrong field".
- Enumerate before sweeping:
  `tshark -G fields | awk -F'\t' '$3 ~ /^usb\./ {print $1, $3}'`, then confirm
  with a one-frame probe. GUI column names do not transfer as filter names
  (the GUI shows "Endpoint: 0x80, Direction: IN" but the filterable names are
  `usb.endpoint_address` and `usb.endpoint_address.direction`).
- Direction: `usb.endpoint_address.direction` 0 = OUT (host→device),
  1 = IN (device→host). Always emit frame number + direction with the payload.

## 3. Extract with the project's own parser; keep frame numbers

- Reuse the repo's extractor on each frame's payload bytes; a second,
  hand-rolled parser can disagree with the judge and you will not know which
  is right.
- Keep original frame numbers and offsets in provenance. A report's frame
  reference ("frame 9433") is a claim to reproduce, not a given — confirm the
  expected object actually sits in that frame before citing it.
- A logical message can span several USB bulk frames. If large `usb.data_len`
  frames each carry the whole chain, the unit is the transfer, not the packet;
  do not assume one object per frame.
- Two span/encoding traps make a working parser look empty or short. An extractor
  that writes frames as HEX TEXT produces a file a binary parse reads as zero
  objects — a false negative indistinguishable from "this frame carries no
  certificate". And a parser that returns the inner `body + signature` span is
  not the outer wrapper: its length is short of a document's "outer TLV total"
  by the wrapper header on every object. Print the span boundaries and reconcile
  one object by hand before trusting a whole-table match.

## 4. Re-derive structure from the data, not from the prior report

- Derive chain / linkage order from the objects themselves (child's CAR ==
  parent's CHR, recursively). Do not inherit the report's notion of which
  certificate is the root or the intermediate.
- Prior analysis docs are candidate lists: re-extract every quoted field and
  verify every quoted signature/hash byte-for-byte. Expect incomplete framing —
  the "reference" certificate may be the leaf of a DIFFERENT chain in the same
  capture, and the failing capture may contain several distinct chains.
- Compare frames by content hash (body hash + signature hash), not by frame
  number. Frames are provable retransmissions only when both match.
- A client-supplied report (docx/PDF) is a derived document: re-derive every
  field it lists from the capture and publish the count ("40/40 fields
  reproduced"). Resolve its caveats one at a time — a blanket "the remaining
  certificates were not independently verified" is often stale for some entries
  and accidentally conservative for another, for a different reason. A signature
  check on a SELF-SIGNED root is internal consistency, not authority: the object
  is supplied by the party being authenticated. Record the trust-anchor gap as a
  disclosure the judge cannot close.

## 5. Red-green on the raw bytes

- Run the frozen judge on: the successful capture (PASS, exact code set), the
  failing capture (FAIL with the predicted code), and a cross-case that
  exhibits the reused material beside the failing artifact.
- A franken / reuse detector is **within-case**: one signature covering two
  bodies only fires when both bodies are in the same case. To prove
  cross-capture reuse, add the sibling certificate as an exhibit to the failing
  case, and keep `chain_order` to the real chain only — two sibling
  certificates put in one chain produce a spurious `CHAIN_BROKEN` that has
  nothing to do with the defect.
- Assert exact code sets and counts, not "contains the expected code". A green
  case that quietly gains an extra failure is a regression, and a red that
  reports three codes when you predicted one is telling you the case is
  mis-constructed.
- Paste exit codes and the non-PASS code list into the deliverable; a bare
  "gate failed" is not a measurement.

## 6. First-appearance scan with direction

- Search the failing capture for the disputed byte pattern (public key, CAR,
  full body prefix) and record frame + direction for every hit.
- Read: a pattern that only ever appears host→device is client-originated; one
  that appears device→host is not. Confirm the device DOES transmit comparable
  objects in the same capture (its own certificate, a root echo) — otherwise
  "never in the IN direction" is a capture blind spot, not a finding.
- Search the successful capture for the same pattern as a control; zero there
  plus zero on the IN direction is the strongest form of the claim.
- Re-derive every count programmatically. A hand scan across a frame list
  miscounts (eight responses, not nine) and the count is load-bearing.

## 7. Do not decode response codes without a specification

- Assigning accept/reject semantics to a response byte is an inference.
  Correlate before asserting: a code that also follows successful transfers is
  not a rejection code, and two leading bytes may be a class/chunk, not a
  verdict.
- If no protocol spec exists, report the framing ("response X follows transfer
  Y"), state the semantics are unexplained, and stop. Do not let a plausible
  decoding enter the deliverable as fact.

## 8. The handoff contract

A handoff must carry: capture hashes, link type, exact frame references, the
field calibration, and — for each expected judge code — the case construction
that produces it. "Expected: SIG_INVALID + FRANKEN" is wrong if FRANKEN needs an
exhibit the case does not contain.
