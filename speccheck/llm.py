"""Talk to the language model. No other module does.

We reach the model through the OpenAI chat API, which two kinds of server speak:
a local one such as vLLM, which every experiment ran on, and OpenAI's own hosted
models. Every call asks for JSON that follows a given JSON schema, so the rest of
the code never has to parse free text.
"""

import json
import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

from openai import BadRequestError, OpenAI

# The parameters a hosted OpenAI model may refuse, each model its own subset:
# the length limit under the name `max_tokens`, a temperature of our choice,
# several answers to one request (`n`), and the request not to think. vLLM
# takes all four. A refusal names the parameter, and `LLM._send` leaves it out
# from then on. The text is what we print on stderr when that changes the run;
# None means it changes nothing.
REFUSABLE = {
    "max_tokens": None,     # the same limit, under its newer name
    "temperature": "it answers at its own temperature",
    "n": "one request is sent for each answer",
    "reasoning_effort": "it thinks as much as it does by itself",
}

# A hosted model counts its thinking against the length limit of an answer.
# When it thinks, we raise the limit by this much, the room OpenAI advises
# keeping free for thinking. A local server doesn't get it: its context window
# is too short.
THINKING_ROOM = 25_000

# How many requests in_threads keeps open at once. 16 requests of 8 answers
# each make 128 answers, the server's --max-num-seqs, which it writes together
# on its GPUs.
THREADS = 16

TEXT = {"type": "string"}


def object_schema(**fields: dict) -> dict:
    """Return the JSON schema of an answer with exactly these fields, in the order the model writes them.

        object_schema(reason=TEXT, answer={"enum": ["yes", "no"]})
    """
    return {"type": "object", "properties": fields, "required": list(fields), "additionalProperties": False}


def array_schema(entry: dict) -> dict:
    """Return the JSON schema of a list whose entries follow `entry`."""
    return {"type": "array", "items": entry}


def in_threads(ask, items, threads: int = THREADS) -> list:
    """Call `ask(item)` for every item, `threads` at a time, and return the results in item order.

    The threads only wait for the server. `ask` must not use Z3, which can't be
    used from several threads at once.
    """
    with ThreadPoolExecutor(max_workers=threads) as pool:
        return list(pool.map(ask, items))


class LLM:
    """A connection to one model on one server."""

    def __init__(self, base_url: str, model: str | None = None, reasoning: str | None = None):
        # base_url   e.g. "http://localhost:18200/v1", or "https://api.openai.com/v1"
        #            for OpenAI's hosted models
        # reasoning  how much the model should think before it answers, in the
        #            server's words: "none", "low", "medium", "high". Without it we
        #            tell a local server nothing (ours starts with thinking off),
        #            and tell a hosted model "none".
        self.hosted = "api.openai.com" in base_url
        # The hosted API offers a hundred models and each request costs money, so
        # we don't leave the choice of model to chance there.
        if self.hosted and not model:
            raise SystemExit("give --model: the hosted API of OpenAI offers many models")
        self.reasoning = reasoning or ("none" if self.hosted else None)
        # The key comes from the OPENAI_API_KEY environment variable. A server
        # started without a key accepts any value, hence "none".
        # timeout: for a long document `formalize._read` may write some 15,000
        # tokens. On a busy server that can take longer than the client's default
        # of 10 minutes, and the client would then send the request again.
        # max_retries: the hosted API allows only so many requests a minute, and we
        # send prompts in bursts. A request turned away for that waits and is sent
        # again, more often than the client's 2 times.
        self.client = OpenAI(base_url=base_url, api_key=os.environ.get("OPENAI_API_KEY", "none"),
                             timeout=1800, max_retries=10 if self.hosted else 2)
        # Without a model name, use the first model the server offers.
        self.model = model or self.client.models.list().data[0].id
        # The parameters this server has refused so far (see REFUSABLE).
        self.refused: set[str] = set()
        # What this connection has cost so far; the evaluation reports it for each
        # change. The lock is there because `ask` runs in threads.
        self.usage = {"requests": 0, "prompt_tokens": 0, "completion_tokens": 0}
        self._lock = threading.Lock()

    def ask(self, system: str, user: str, schema: dict,
            samples: int = 1, temperature: float = 0.0, max_tokens: int = 4096) -> list[dict]:
        """Send one prompt and return up to `samples` independent answers, parsed from JSON.

        `system` holds the instructions of a stage, `user` the data of this call. The
        server holds the model to `schema` while it writes ("structured output"). A
        `temperature` above 0 gives the variety `formalize` needs to find a second
        reading; on a server that batches requests, even 0 isn't perfectly repeatable.
        An answer that isn't valid JSON, for example one cut off by `max_tokens`, is
        dropped.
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

        A local server takes the request as it is and gives one response. A server
        that refuses a parameter of REFUSABLE, as OpenAI's does, gets the request
        again without it, and so does every later request on this connection.
        `max_tokens` then goes under its newer name, `max_completion_tokens`; without
        `temperature` the model uses its own (1); without `n` we send one request per
        answer, all at once, and get one response for each.
        """
        create = self.client.chat.completions.create
        while True:
            # A copy, because another thread may learn of a refusal while this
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
