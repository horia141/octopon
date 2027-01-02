"""A model that only pretends, for tests of agents that want one."""

import json
import threading
import time
from collections.abc import Sequence
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import TracebackType
from typing import Any, Self

# A part of what the model says, as in its API. A number is an error with that status.
Block = dict[str, Any]
Move = list[Block] | int


class PretendModel:
    """A model that only pretends. It is a web server that answers as the real one does.

    Each time that it is asked it makes the next of its moves, whatever it is asked. It costs
    the same each time.
    """

    def __init__(
        self,
        *moves: Move,
        seconds_between_words: float = 0.0,
        stop_reason: str | None = None,
    ) -> None:
        """Constructor."""
        self.moves: Sequence[Move] = moves
        self.seconds_between_words = seconds_between_words
        # Why it stops, if it is not because it is done or wants to use a tool.
        self.stop_reason = stop_reason
        # What it was asked, all of it each time.
        self.asked: list[Block] = []
        self._server = ThreadingHTTPServer(("127.0.0.1", 0), self._handler())

    def __enter__(self) -> Self:
        """Start it."""
        threading.Thread(target=self._server.serve_forever, daemon=True).start()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Stop it."""
        self._server.shutdown()
        self._server.server_close()

    @property
    def url(self) -> str:
        """Where it is."""
        return f"http://127.0.0.1:{self._server.server_port}"

    def was_told(self, text: str) -> bool:
        """Whether something was anywhere in what it was asked last."""
        return text in json.dumps(self.asked[-1])

    def _handler(self) -> type[BaseHTTPRequestHandler]:
        model = self

        class Handler(BaseHTTPRequestHandler):
            """Answers requests."""

            def log_message(self, *_: object) -> None:
                """Say nothing of them."""

            def do_POST(self) -> None:  # noqa: N802
                """Make the next move."""
                size = int(self.headers["content-length"])
                asked = json.loads(self.rfile.read(size))
                if not asked.get("tools"):
                    # It is for something on the side, such as a title.
                    self._say([says("Fine")], "end_turn")
                    return
                model.asked.append(asked)
                at = len(model.asked) - 1
                move = model.moves[at] if at < len(model.moves) else [says("Done")]
                if isinstance(move, int):
                    self._fail(move)
                    return
                wants_tool = any(block["type"] == "tool_use" for block in move)
                self._say(
                    move,
                    model.stop_reason or ("tool_use" if wants_tool else "end_turn"),
                )

            def _fail(self, status: int) -> None:
                error = {"type": "api_error", "message": "The model broke"}
                content = json.dumps({"type": "error", "error": error}).encode()
                self.send_response(status)
                self.send_header("content-type", "application/json")
                self.send_header("content-length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)

            def _say(self, blocks: list[Block], stop_reason: str) -> None:
                self.send_response(200)
                self.send_header("content-type", "text/event-stream")
                self.end_headers()
                try:
                    self._stream(blocks, stop_reason)
                except ConnectionError:
                    # Nobody wants to hear the rest.
                    pass

            def _stream(self, blocks: list[Block], stop_reason: str) -> None:
                message: Block = {
                    "id": f"msg_{time.time_ns()}",
                    "type": "message",
                    "role": "assistant",
                    "model": "pretend",
                    "content": [],
                    "stop_reason": None,
                    "stop_sequence": None,
                    "usage": {"input_tokens": 1000, "output_tokens": 1},
                }
                self._event("message_start", message=message)
                for index, block in enumerate(blocks):
                    start, deltas = _in_parts(block)
                    self._event("content_block_start", index=index, content_block=start)
                    for delta in deltas:
                        self._event("content_block_delta", index=index, delta=delta)
                        time.sleep(model.seconds_between_words)
                    self._event("content_block_stop", index=index)
                self._event(
                    "message_delta",
                    delta={"stop_reason": stop_reason, "stop_sequence": None},
                    usage={"output_tokens": 1000},
                )
                self._event("message_stop")

            def _event(self, kind: str, **what: object) -> None:
                data = json.dumps({"type": kind, **what})
                self.wfile.write(f"event: {kind}\ndata: {data}\n\n".encode())
                self.wfile.flush()

        return Handler


def says(text: str) -> Block:
    """It says something."""
    return {"type": "text", "text": text}


def notes(text: str) -> Block:
    """It says how far it is, while it thinks."""
    return {"type": "thinking", "thinking": text, "signature": "c2ln"}


def uses(tool: str, tool_use_id: str, **tool_input: object) -> Block:
    """It wants to use a tool."""
    return {"type": "tool_use", "id": tool_use_id, "name": tool, "input": tool_input}


def _in_parts(block: Block) -> tuple[Block, list[Block]]:
    """How a part of what it says starts, and what comes after that bit by bit."""
    match block:
        case {"type": "text", "text": text}:
            words = text.split(" ")
            return says(""), [
                {"type": "text_delta", "text": word if at == 0 else f" {word}"}
                for at, word in enumerate(words)
            ]
        case {"type": "thinking", "thinking": text, "signature": signature}:
            return notes(""), [
                {"type": "thinking_delta", "thinking": text},
                {"type": "signature_delta", "signature": signature},
            ]
        case _:
            whole = json.dumps(block["input"])
            return {**block, "input": {}}, [
                {"type": "input_json_delta", "partial_json": whole}
            ]
