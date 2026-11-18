# UI Directory

`ui/index.html` is the Clarity Engine 2.0 static browser UI. FastAPI serves it at `/` and mounts `/ui/*` for static assets.

- **Default view:** 5-question **Intent Capture** conversational wizard, 4-step plain-language output card, review-gated registry approval, and **Registered Missions** browser.
- **Advanced Mode:** Toggleable mode revealing **Diff** and **Editor** tabs, optional project context/route overrides, and raw JSON manifests.

Keep the UI build-free unless a new scoped plan explicitly introduces a frontend toolchain.
