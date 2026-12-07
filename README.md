# RAG source verification protocol

Open Protocol.html in any modern browser to follow the procedure, print the checklist, or use the worked example. The diagram is embedded and the guide works offline.

## Run an audit on Windows

Open PowerShell in the extracted project folder. With Python 3.8+ installed, run:

    py audit.py examples/revise.json

Expected output is REVISE. The accept.json and reject.json records demonstrate the other outcomes. On macOS or Linux use python3 in place of py. No package installation or API key is required.

## Review your own answer

Copy examples/revise.json, replace the question, answer, reviewer, version and source passages, and create one claims entry per independently verifiable assertion. Include document locations, dates and retrieval details as additional metadata when available. Every evidence quote must be a verbatim substring of its named passage. A failing record can include conflicting evidence or an empty evidence list when support is absent.

Use the seven named checks in the template. The analyst assigns pass, fix or block using the guide, explains the evidence in reason, and supplies action for failed checks. Set coverage_confirmed only after verifying the claim inventory. Set question_answered based on the submitted version. Run the script on the new filename. Keep revised versions in separate records.

The script validates record structure and quotation traceability and applies the decision rules. The analyst judges meaning and coverage. Incomplete records return an input error (exit status 2) and no decision. All completed dispositions exit with status 0.

## Verify the implementation

    py -m unittest -v
