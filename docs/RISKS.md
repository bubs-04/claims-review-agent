# Risks and Responsible AI

## Privacy
- All data is synthetic. No real patient information is used.
- The member ID is removed before any claim goes to the language model.
- In production, names, dates of birth and other identifiers would also be stripped, and the model would run under a signed data agreement.

## Hallucination
- The model only sees facts returned by tools and rules retrieved from the plan documents.
- It is told to cite the rule section it relies on and to say when it is unsure.
- Prices come from a lookup, never from the model.

## Human oversight
- The agent recommends. It never approves or denies a claim.
- Every review is written to an audit log with time, flags and explanation.

## Security
- API keys live in a .env file that is excluded from Git.
- A production version would add authentication, role-based access and encrypted storage.

## Known limitations
- Risk rules are simple thresholds and will miss subtle problems.
- Retrieval covers a small synthetic rulebook.
- No automated evaluation of explanation quality yet.

## Next steps
- Add an evaluation script that scores the agent against the planted problems.
- Add monitoring for model errors and cost.
