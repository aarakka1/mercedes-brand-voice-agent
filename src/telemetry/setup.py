"""
OpenTelemetry + Grafana Cloud setup.

Initialise once at pipeline startup. If Grafana credentials are absent,
the module falls back to no-op providers so the app runs without telemetry.
"""

import base64
import logging

from opentelemetry import metrics, trace
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

from src.config import GRAFANA_API_KEY, GRAFANA_INSTANCE_ID, GRAFANA_OTLP_ENDPOINT

logger = logging.getLogger(__name__)

SERVICE_NAME = "mercedes-brand-voice-agent"
_initialised = False


def init_telemetry() -> None:
    global _initialised
    if _initialised:
        return
    _initialised = True

    resource = Resource.create({"service.name": SERVICE_NAME})

    if not (GRAFANA_OTLP_ENDPOINT and GRAFANA_INSTANCE_ID and GRAFANA_API_KEY):
        # No credentials — use SDK with no exporters (traces/metrics still work
        # in-process but nothing is shipped remotely).
        trace.set_tracer_provider(TracerProvider(resource=resource))
        metrics.set_meter_provider(MeterProvider(resource=resource))
        logger.info("[telemetry] Grafana credentials not set — running in local-only mode.")
        return

    from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
    from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

    auth = base64.b64encode(
        f"{GRAFANA_INSTANCE_ID}:{GRAFANA_API_KEY}".encode()
    ).decode()
    headers = {"Authorization": f"Basic {auth}"}

    # ── Traces ──────────────────────────────────────────────────────────────
    trace_exporter = OTLPSpanExporter(
        endpoint=f"{GRAFANA_OTLP_ENDPOINT}/v1/traces",
        headers=headers,
    )
    tracer_provider = TracerProvider(resource=resource)
    tracer_provider.add_span_processor(BatchSpanProcessor(trace_exporter))
    trace.set_tracer_provider(tracer_provider)

    # ── Metrics ─────────────────────────────────────────────────────────────
    metric_exporter = OTLPMetricExporter(
        endpoint=f"{GRAFANA_OTLP_ENDPOINT}/v1/metrics",
        headers=headers,
    )
    reader = PeriodicExportingMetricReader(
        metric_exporter, export_interval_millis=30_000
    )
    metrics.set_meter_provider(MeterProvider(resource=resource, metric_readers=[reader]))

    logger.info("[telemetry] OpenTelemetry initialised → Grafana Cloud.")


def get_tracer() -> trace.Tracer:
    return trace.get_tracer(SERVICE_NAME)


def get_meter() -> metrics.Meter:
    return metrics.get_meter(SERVICE_NAME)
