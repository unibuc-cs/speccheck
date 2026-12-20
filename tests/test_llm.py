"""Tests for the connection to the model (speccheck/llm.py), against a stand-in server on this machine.

A local server takes a request as it is. A hosted OpenAI model may refuse
parts of it. The stand-in refuses them in OpenAI's words, and records what
it was sent.
"""

import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
from openai import BadRequestError

from speccheck.llm import LLM, THINKING_ROOM

SCHEMA = {"type": "object", "properties": {"word": {"type": "string"}},
          "required": ["word"], "additionalProperties": False}

# What OpenAI answers when a model doesn't take a parameter: (code, message).
OPENAI_SAYS = {
    "max_tokens": ("unsupported_parameter", "Unsupported parameter: 'max_tokens' is not supported with this model. "
                                            "Use 'max_completion_tokens' instead."),
    "temperature": ("unsupported_value", "Unsupported value: 'temperature' does not support 0.7 with this model. "
                                         "Only the default (1) value is supported."),
    "n": ("unsupported_parameter", "Unsupported parameter: 'n' is not supported with this model."),
    "reasoning_effort": ("unsupported_value", "Unsupported value: 'reasoning_effort' does not support 'none'."),
}


class StandIn(ThreadingHTTPServer):
    """A model server that refuses the parameters in `refuses` and keeps every request it got."""

    def __init__(self, refuses=(), error=None, delay=0.0):
        super().__init__(("127.0.0.1", 0), _Handler)
        self.refuses = refuses      # keys of OPENAI_SAYS
        self.error = error          # or: one error body for every request
        self.delay = delay          # seconds before each answer
        self.requests = []          # the JSON bodies, in the order they came
        threading.Thread(target=self.serve_forever, daemon=True).start()

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.server_address[1]}/v1"


class _Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_POST(self):
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append(request)
        time.sleep(self.server.delay)
        refused = next((name for name in self.server.refuses if name in request), None)
        if self.server.error or refused:
            code, message = OPENAI_SAYS[refused] if refused else (None, None)
            error = self.server.error or {"message": message, "type": "invalid_request_error",
                                          "param": refused, "code": code}
            return self._answer(400, {"error": error})
        choices = [{"index": i, "finish_reason": "stop",
                    "message": {"role": "assistant", "content": json.dumps({"word": "yes"})}}
                   for i in range(request.get("n", 1))]
        self._answer(200, {"id": "x", "object": "chat.completion", "created": 0, "model": "m", "choices": choices,
                           "usage": {"prompt_tokens": 10, "completion_tokens": 2, "total_tokens": 12}})

    def _answer(self, status: int, body: dict) -> None:
        data = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


def test_a_local_server_gets_the_request_as_it_is():
    server = StandIn()
    llm = LLM(server.url, "m")
    answers = llm.ask("system", "user", SCHEMA, samples=3, temperature=0.7, max_tokens=500)
    assert answers == [{"word": "yes"}] * 3
    [request] = server.requests
    assert set(request) == {"model", "messages", "response_format", "n", "temperature", "max_tokens"}
    assert (request["n"], request["temperature"], request["max_tokens"]) == (3, 0.7, 500)
    assert llm.usage == {"requests": 1, "prompt_tokens": 10, "completion_tokens": 2}


def test_what_a_hosted_model_refuses_is_left_out_from_then_on():
    server = StandIn(refuses=("max_tokens", "temperature", "n"))
    llm = LLM(server.url, "m")
    assert llm.ask("system", "user", SCHEMA, samples=3, temperature=0.7, max_tokens=500) == [{"word": "yes"}] * 3
    assert llm.refused == {"max_tokens", "temperature", "n"}
    # three refusals, then one request for each of the three answers
    assert len(server.requests) == 6
    for request in server.requests[3:]:
        assert set(request) == {"model", "messages", "response_format", "max_completion_tokens"}
        assert request["max_completion_tokens"] == 500
    # the next prompt goes out in that form straight away
    assert llm.ask("system", "user", SCHEMA, samples=2) == [{"word": "yes"}] * 2
    assert len(server.requests) == 8
    assert llm.usage["requests"] == 5


def as_hosted(server: StandIn) -> LLM:
    """Return a connection to the stand-in that's treated like one to api.openai.com."""
    llm = LLM(server.url, "m")
    llm.hosted, llm.reasoning = True, "none"
    return llm


def test_the_hosted_api_is_asked_not_to_think_and_needs_the_name_of_a_model():
    with pytest.raises(SystemExit):
        LLM("https://api.openai.com/v1")
    assert LLM("https://api.openai.com/v1", "m").hosted
    server = StandIn(refuses=("max_tokens",))
    assert not LLM(server.url, "m").hosted
    as_hosted(server).ask("system", "user", SCHEMA)
    assert server.requests[-1]["reasoning_effort"] == "none"
    assert server.requests[-1]["max_completion_tokens"] == 4096
    # a model that refuses reasoning_effort is asked without it, and its limit gets room for its thinking
    older = StandIn(refuses=("reasoning_effort",))
    llm = as_hosted(older)
    assert llm.ask("system", "user", SCHEMA) == [{"word": "yes"}]
    assert "reasoning_effort" not in older.requests[-1]
    assert llm.ask("system", "user", SCHEMA, max_tokens=100) == [{"word": "yes"}]
    assert older.requests[-1]["max_tokens"] == 100 + THINKING_ROOM


def test_how_much_the_model_thinks_can_be_said_to_any_server():
    server = StandIn()
    LLM(server.url, "m").ask("system", "user", SCHEMA)
    assert "reasoning_effort" not in server.requests[-1]        # a local server is told nothing
    LLM(server.url, "m", reasoning="low").ask("system", "user", SCHEMA, max_tokens=100)
    assert server.requests[-1]["reasoning_effort"] == "low"
    assert server.requests[-1]["max_tokens"] == 100             # and its limit is unchanged
    assert LLM("https://api.openai.com/v1", "m").reasoning == "none"
    assert LLM("https://api.openai.com/v1", "m", "high").reasoning == "high"


def test_requests_that_were_on_their_way_when_a_refusal_came_are_sent_again():
    # four prompts at once: each is refused before any of them learns of the refusal
    server = StandIn(refuses=("temperature",), delay=0.3)
    llm = LLM(server.url, "m")
    with ThreadPoolExecutor(4) as pool:
        answers = list(pool.map(lambda _: llm.ask("system", "user", SCHEMA, temperature=0.7), range(4)))
    assert answers == [[{"word": "yes"}]] * 4
    assert len(server.requests) == 8


def test_any_other_error_of_the_server_is_raised_as_before():
    # what vLLM answers when a document is too long for the model
    server = StandIn(error={"message": "'max_tokens' or 'max_completion_tokens' is too large: 24576.",
                            "type": "BadRequestError", "param": None, "code": 400})
    llm = LLM(server.url, "m")
    with pytest.raises(BadRequestError):
        llm.ask("system", "user", SCHEMA)
    assert len(server.requests) == 1 and not llm.refused
