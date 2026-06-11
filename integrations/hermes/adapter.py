from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterable, Mapping


class HermesUnavailableError(RuntimeError):
    pass


def _env_enabled(name: str, default: str = "false") -> bool:
    return os.environ.get(name, default).strip().lower() in {"1", "true", "yes", "on"}


@dataclass
class PrometheusHermesAdapter:
    """
    Thin integration layer for Prometheus' scout->writer->rep->closer loop.

    This adapter keeps Daedalus as the source of truth by importing the
    Hermes client surface from Daedalus at runtime when enabled.
    """

    agent_id: str = "prometheus"
    enabled_env: str = "HERMES_ENABLED"

    def __post_init__(self) -> None:
        self.enabled = _env_enabled(self.enabled_env, "false")
        self._client = None
        if self.enabled:
            try:
                from integrations.hermes_client import HermesClient  # type: ignore
            except Exception as exc:  # pragma: no cover - optional dependency path
                raise HermesUnavailableError(
                    "HERMES_ENABLED=true but Daedalus Hermes client is unavailable. "
                    "Install or vendor Daedalus integrations/hermes_client.py."
                ) from exc
            self._client = HermesClient()

    def register(self, capabilities: Iterable[str]) -> None:
        if self._client is None:
            return
        self._client.register_agent(self.agent_id, capabilities)

    def load_memory(self) -> Dict[str, Any]:
        if self._client is None:
            return {}
        return self._client.load_memory(self.agent_id)

    def save_memory(self, payload: Dict[str, Any]) -> None:
        if self._client is None:
            return
        self._client.save_memory(self.agent_id, payload)

    def recover(self, error_context: Dict[str, Any], retry_fn: Callable[[], Any]) -> Any:
        if self._client is None:
            raise
        return self._client.self_heal(error_context, retry_fn)


def run_loop_with_hermes(
    stage_handlers: Mapping[str, Callable[[Dict[str, Any]], Dict[str, Any]]],
    *,
    model_context: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """
    Execute scout->writer->rep->closer with optional Hermes durable memory.

    Governance checks must run before any stage reaches this adapter.
    """
    adapter = PrometheusHermesAdapter()
    adapter.register(
        capabilities=[
            "outbound-loop",
            "scout",
            "writer",
            "rep",
            "closer",
            "shared-memory",
        ]
    )

    memory = adapter.load_memory()
    shared_context: Dict[str, Any] = {
        "memory": memory,
        "model_context": model_context or {},  # model-agnostic passthrough
        "stages": {},
    }

    def _execute_once() -> Dict[str, Any]:
        output = shared_context
        for stage_name in ("scout", "writer", "rep", "closer"):
            handler = stage_handlers[stage_name]
            output["stages"][stage_name] = handler(output)
        return output

    try:
        result = _execute_once()
    except Exception as exc:
        error_context = {
            "agent_id": adapter.agent_id,
            "stage_order": ["scout", "writer", "rep", "closer"],
            "error": str(exc),
        }
        if adapter.enabled:
            result = adapter.recover(error_context, _execute_once)
        else:
            raise

    adapter.save_memory(result)
    return result
