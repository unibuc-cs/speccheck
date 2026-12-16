"""llm.py: the only place that talks to the language model.

The model is reached through the OpenAI chat API. Two kinds of server speak
it: a local one such as vLLM, on which every experiment ran, and the hosted
models of OpenAI itself. Every call asks for JSON that must follow a given
JSON schema, so the rest of the code never has to parse free text.
"""

import json
import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

from openai import BadRequestError, OpenAI

# What a hosted model of OpenAI may refuse in a request, each model its own
# part: the length limit under the name `max_tokens`, a temperature of our
# choice, several answers to one request (`n`), the request not to think.
# vLLM takes all four. A refusal names the parameter, and the connection then
# leaves it out (`LLM._send`). Where that changes the run, the user is told so.
REFUSABLE = {
    "max_tokens": None,     # the same limit, under its newer name
    "temperature": "it answers at its own temperature",
    "n": "one request is sent for each answer",
    "reasoning_effort": "it thinks as much as it does by itself",
}

# A hosted model counts its thinking in the limit of an answer. When it
# thinks, the limit is raised by this much, which is what OpenAI advises to
# keep free for thinking. (Not for a local server: its window is too short.)
THINKING_ROOM = 25_000

# Requests open at once (in_threads). 16 requests of 8 answers each are 128
# answers, the server's --max-num-seqs; it writes them together on its GPUs.
THREADS = 16

TEXT = {"type": "string"}


def form(**fields: dict) -> dict:
    """The JSON schema of an answer with exactly these fields, which the model writes in this order.

        form(reason=TEXT, answer={"enum": ["yes", "no"]})
    """
    return {"type": "object", "properties": fields, "required": list(fields), "additionalProperties": False}


def several(entry: dict) -> dict:
    """The JSON schema of a list whose entries follow `entry`."""
    return {"type": "array", "items": entry}


def in_threads(ask, items, threads: int = THREADS) -> list:
    """`ask(item)` for every item, `threads` at a time; the results in the order of the items.

    The threads only wait for the server. `ask` must not use Z3: the solver
    is not to be used from several threads at the same time.
    """
    with ThreadPoolExecutor(max_workers=threads) as pool:
        return list(pool.map(ask, items))


class LLM:
    """A connection to one model on one server."""

    def __init__(self, base_url: str, model: str | None = None, reasoning: str | None = None):
        # base_url   e.g. "http://localhost:18200/v1", or
        #            "https://api.openai.com/v1" for the hosted models of OpenAI
        # reasoning  how much the model is to think before it answers, in the
        #            server's words: "none", "low", "medium", "high". Without
        #            it a local server is told nothing (ours is started with
        #            thinking off), and a hosted model is told "none".
        self.hosted = "api.openai.com" in base_url
        # The hosted API offers a hundred models, and each request costs money,
        # so the model is not left to chance there.
        if self.hosted and not model:
            raise SystemExit("give --model: the hosted API of OpenAI offers many models")
        self.reasoning = reasoning or ("none" if self.hosted else None)
        # The key comes from the OPENAI_API_KEY environment variable. A server
        # started without a key accepts any value, hence "none".
        # timeout: for a long document `formalize._read` may write some 15,000
        # tokens, which on a busy server can take longer than the client's
        # default of 10 minutes; the client would then send the request again.
        # max_retries: the hosted API allows a number of requests a minute, and
        # the tool sends its prompts in bursts. A request that is turned away
        # for that waits and is sent again, more often than the client's 2.
        self.client = OpenAI(base_url=base_url, api_key=os.environ.get("OPENAI_API_KEY", "none"),
                             timeout=1800, max_retries=10 if self.hosted else 2)
        # If no model name is given, use the (first) model the server offers.
        self.model = model or self.client.models.list().data[0].id
        # The parameters this server has refused so far (see REFUSABLE).
        self.refused: set[str] = set()
        # What this connection has cost so far; the evaluation reports it for
        # each change. (`ask` is called from threads.)
        self.usage = {"requests": 0, "prompt_tokens": 0, "completion_tokens": 0}
        self._lock = threading.Lock()

    def ask(self, system: str, user: str, schema: dict,
            samples: int = 1, temperature: float = 0.0, max_tokens: int = 4096) -> list[dict]:
        """Send one prompt and return the answers as parsed JSON objects.

        system       the task instructions (the same for every call of a stage)
        user         the data for this particular call
        schema       JSON schema the answer must follow; the server enforces it
                     while the model writes ("structured output")
        samples      how many independent answers to draw for the same prompt
        temperature  0 = the most likely answer; higher = more variety, which
                     `formalize` needs: it compares several translations of
                     one rule to find a second reading. (On a server that
                     batches requests, 0 is still not perfectly repeatable.)
        max_tokens   the longest answer allowed. `formalize._read`, which
                     lists the rules and symbols of a whole document, asks
                     for more than the default.

        Returns up to `samples` dicts. An answer that is not valid JSON (for
        example cut off by the length limit) is dropped.
        """
        request = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "response_format": {
                "type": "json_schema",
                "json_schema": {"name": "answer", "schema": schema, "strict": True},
            },
            "n": samples,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if self.reasoning:
            request["reasoning_effort"] = self.reasoning
        if self.hosted and (self.reasoning != "none" or "reasoning_effort" in self.refused):
            request["max_tokens"] = max_tokens + THINKING_ROOM
        responses = self._send(request)
        with self._lock:
            self.usage["requests"] += len(responses)
            for response in responses:
                if response.usage:
                    self.usage["prompt_tokens"] += response.usage.prompt_tokens
                    self.usage["completion_tokens"] += response.usage.completion_tokens
        answers = []
        for response in responses:
            for choice in response.choices:
                try:
                    answers.append(json.loads(choice.message.content))
                except (TypeError, ValueError):
                    pass
        return answers

    def _send(self, request: dict) -> list:
        """Send a request in the form this server takes, and return its responses.

        A local server takes the request as it is and gives one response.
        A server that refuses a parameter of REFUSABLE, in the way OpenAI
        does, gets the request again without it, and so does every later
        request of this connection:

            max_tokens        the same limit under its newer name,
                              `max_completion_tokens`
            temperature       left out: the model then uses its own (1)
            n                 one request for each answer, sent together;
                              that gives one response for each
            reasoning_effort  left out: the model then thinks as much as it
                              does by itself

        The last three are said once, on stderr: the run is then not the
        one that was asked for.
        """
        create = self.client.chat.completions.create
        while True:
            # A copy: another thread may learn of a refusal while this
            # request is on its way.
            refused = set(self.refused)
            body = {name: value for name, value in request.items() if name not in refused}
            if "max_tokens" in refused:
                body["max_completion_tokens"] = request["max_tokens"]
            copies = request["n"] if "n" in refused else 1
            try:
                if copies == 1:
                    return [create(**body)]
                with ThreadPoolExecutor(copies) as pool:
                    return list(pool.map(lambda _: create(**body), range(copies)))
            except BadRequestError as error:
                refusal = error.code in ("unsupported_parameter", "unsupported_value")
                if not refusal or error.param not in REFUSABLE or error.param in refused:
                    raise
                with self._lock:
                    first = error.param not in self.refused
                    self.refused.add(error.param)
                if first and REFUSABLE[error.param]:
                    print(f"speccheck: {self.model} refuses {error.param}={request[error.param]}: "
                          f"{REFUSABLE[error.param]}", file=sys.stderr)
