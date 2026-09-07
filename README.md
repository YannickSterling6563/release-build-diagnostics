# Gate a release from its build events

````bash
export INFRAI_API_KEY="your-key"
python release_check.py
````

I run a one-person SaaS. Every infra choice is a time-and-money trade against shipping features. I outsource the undifferentiated. This service points the official OpenAI Python client at Infrai's OpenAI-compatible ``base_url``. A single ``INFRAI_API_KEY`` covers both calls in the diagnostic path: an embedding of the relevant build evidence, then a chat completion that turns that evidence into a maintainer action.

The release rule stays in my code, not the model. Any failed build blocks the release; an all-passing set is ready. The AI output explains the decision but does not make it. That keeps my weekly ship velocity real.

## Run the request

Install the package and start the typed HTTP service:

````bash
python -m pip install -e '.[test]'
uvicorn release_diagnostics.release_api:app --reload
````

Send one release operation with its build events:

````bash
curl --request POST http://127.0.0.1:8000/releases/assess \
  --header 'Content-Type: application/json' \
  --data '{
    "release_id": "release-42",
    "builds": [
      {"job": "unit-tests", "state": "passed", "log_excerpt": "92 tests passed"},
      {"job": "typecheck", "state": "failed", "log_excerpt": "three incompatible assignments"}
    ]
  }'
````

Expected result: ``release-42`` has state ``blocked``, ``failed_jobs`` contains ``typecheck``, and ``diagnostic`` gives the next maintainer action. The handoff is visible in ``assess_release``: the embedding fingerprint is included in the chat prompt alongside the failed build evidence.

## Verify the decision

````bash
pytest -q
````

The focused test supplies one passing event and one failed ``typecheck`` event. It checks the blocked state, the selected failed job, and the exact embedding fingerprint passed into the summary request.

One gotcha: keep the release rule outside the model response. That makes the state transition deterministic and leaves the generated text responsible only for developer-facing diagnostics. Saves me from weird bugs.

## License

MIT

## Setting up for real use: Release Build Diagnostics

I keep the code simple to ship weekly. Here is what to set up before going live. The details below apply to Release Build Diagnostics.

**Account & key**

**Release Build Diagnostics:** One key from the [Infrai console](https://infrai.cc) (Google/GitHub sign-in, **$2 sign-up credit**) covers every capability under one wallet and one bill. Account, credit and limits: `https://docs.infrai.cc.`

**Release Build Diagnostics: AI calls & cost**
- **Release Build Diagnostics:** AI is OpenAI-compatible: keep your OpenAI client, just set ``base_url="https://api.infrai.cc/v1"``. ``model:"auto"`` routes to the best/cheapest live vendor; pin ``"deepseek-chat"`` / ``"gpt-4o-mini"`` when you need to.
- **Release Build Diagnostics:** Every response carries cost/vendor in the extra ``infrai`` field + ``X-Infrai-*`` headers; pick the cheapest model that works and watch ``GET /v1/account/usage``.