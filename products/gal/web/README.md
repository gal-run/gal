# web app

The two screens of the GAL dashboard that [question 001](../../../research/agent-configuration/001-what-is-it-called/README.md) changed:

- **Configurations**: an approved configuration grouped into guidance, controls and neither, with the standard that defines each part (question 005; sample data, invented organization);
- **Agents**: the study's 27 agents, each with the rule that decides when an allow and a deny both match. Each opens to its parts (question 002: the agent's own name for each kind, its effect and its trigger), what happens when several apply (question 003), which instruction files reach it (question 008, six agents) and which one it follows (question 010, Codex), how far a rule about a file reaches (question 006), what it does with files written for another agent (question 004) and its files (question 001: the file its documentation names, and its half).

Next.js. The pages are rendered on the server from the [registry service](../services/registry/); the browser talks only to this app. There is no sign-in and nothing is stored. `GAL_REGISTRY_URL` says where the service is (default `http://127.0.0.1:8411`).

This is written for this repository. The full dashboard at app.gal.run (accounts, organizations, editing) is not here.
