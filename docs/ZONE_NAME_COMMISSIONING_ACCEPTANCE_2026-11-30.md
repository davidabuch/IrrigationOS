# Descriptive zone naming — production acceptance

2026-11-30

Core v1.0.69, merge 464751231215c9c45434bb306e485e672ea9b889 (PR #118); PWA v0.1.6, merge 42c3d361b427b64f268b9f91fca40e926105d225 (PR #10).

Feature CI passed on both repositories; user confirmed post-merge CI and performed installations. Supervisor confirmed PWA running and Marketplace confirmed Core installed. Authenticated PWA GET returned commissioned profiles for slots 1 and 2. Following homeowner GUI edit, authoritative GET returned zone.1 name `Front Yard by Street`. After homeowner HA restart, GET returned the same name, health HEALTHY, cloud connected and watering inactive. No physical commands were issued by this commissioning workflow. Leave the homeowner's descriptive name intact.

Normal recovery may take approximately seven minutes following restart or update; do not treat initialization alone as failure.

Open follow-up: reconcile enabled physical slots 4 and 5 with commissioned profiles; verify physical observation inventory. Do not synthesize plant evidence or alter execution authorization. Next feature: explicit commissioning of missing profiles and plant-group editing. Browser interaction was performed by homeowner, not independently observed by the agent.
