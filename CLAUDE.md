# KIP — Knowledge Integration Platform

## What this SDK does

KIP connects enterprise systems (SQL, REST, CSV, JSON, and more), extracts structured knowledge, normalizes it, resolves entity identities across sources, and produces **EvidencePackages** — ready for governance by HGKP and reasoning by HRP.

KIP never decides what is true. It determines:

> "These sources appear to describe the same real-world entity."

Truth is governed by HGKP. Reasoning belongs to HRP.

## Position in the Platform

```
Enterprise Sources
      │
      ▼
    KIP          ← you are here
      │
  EvidencePackage
      │
      ▼
    HGKP (governance)
      │
    ApprovedKnowledge
      │
      ▼
     HRP (reasoning)
      │
      ▼
AI Agents • RAG • APIs • Search
```

## Quick Start

```bash
uv sync --all-extras    # install all dependencies + dev tools
make test               # run full test suite
make lint               # ruff check
make format             # ruff format
make type-check         # mypy --strict
make check              # lint + format-check + type-check + test
```

## Directory Map

```
src/kip/
├── __init__.py          # Public API — re-exports all key symbols
├── domain/              # Pure Python + Pydantic. ZERO I/O.
│   ├── enums.py         # SourceType, ConnectorState, ExtractionMethod, etc., utcnow()
│   ├── source.py        # SourceConfig — frozen connector configuration
│   ├── record.py        # SourceRecord — frozen raw data unit
│   ├── canonical.py     # CanonicalRecord — normalized, mapped output
│   └── evidence.py      # EvidencePackage — frozen, HGKP-ready output
├── connectors/
│   ├── base.py          # AbstractConnector Protocol (@runtime_checkable)
│   ├── csv.py           # CSVConnector
│   ├── json.py          # JSONConnector
│   ├── rest.py          # RESTConnector [kip[rest]]
│   └── sql.py           # SQLConnector  [kip[sql]]
├── extraction/
│   ├── base.py          # AbstractExtractor Protocol + ExtractionResult
│   ├── structured.py    # StructuredExtractor — dict rows passthrough with field mapping
│   └── llm.py           # LLMExtractor — Claude [kip[llm]]
├── normalization/
│   ├── base.py          # AbstractNormalizer Protocol
│   ├── units.py         # UnitsNormalizer — converts to SI units
│   ├── time.py          # TimeNormalizer — ISO 8601 output
│   ├── currency.py      # CurrencyNormalizer — {amount, currency} dict
│   └── enum.py          # EnumNormalizer — case-insensitive lookup
├── resolution/
│   ├── base.py          # AbstractResolver Protocol + MatchResult
│   ├── deterministic.py # DeterministicResolver — exact key matching
│   └── fuzzy.py         # FuzzyResolver — rapidfuzz [kip[fuzzy]]
├── mapping/
│   ├── base.py          # AbstractMapper Protocol
│   └── schema_mapper.py # SchemaMapper + FieldMapping
├── pipeline/
│   ├── builder.py       # PipelineConfig — declarative pipeline definition
│   └── runner.py        # PipelineRunner — orchestrates all stages
├── stores/
│   ├── base.py          # AbstractKIPStore Protocol (@runtime_checkable)
│   └── memory.py        # InMemoryKIPStore — for tests and small deployments
├── mcp/
│   └── server.py        # KIPMCPServer wrapping FastMCP
└── integrations/
    └── hgkp.py          # HGKPIntegration — submit EvidencePackages to HGKP

tests/
├── conftest.py           # Shared fixtures: store, sample_source_config, sample_record
├── unit/                 # Pure logic — no network, no disk
└── integration/          # Full pipeline with in-memory store

examples/
├── quickstart.py         # CSV → EvidencePackage → print
└── hgkp_integration.py  # Feed EvidencePackages into HGKP
```

## Key Domain Models

### SourceRecord
Raw data unit from any connector. **Frozen.**

```python
SourceRecord(
    id="01JN...",            # ULID
    source_id="my-csv",      # connector instance identifier
    raw_data={"name": "X"},  # raw dict from source
    source_uri="data/x.csv",
    source_type=SourceType.CSV,
    extracted_at=datetime(...)
)
```

### CanonicalRecord
After normalization + schema mapping:

```python
CanonicalRecord(
    id="01JN...",
    source_record_id="01JN...",
    subject="ProductX",
    predicate="has_capability",
    object_value="realtime-sync",
    object_type="string",
    domain="product",
    ontology_class="Product.capability",
    entity_id="01JN...",       # set after resolution
    confidence_score=0.95,
)
```

### EvidencePackage
HGKP-ready output. **Frozen.** Fields match `hgkp.ApprovalEngine.submit_candidate()`.

```python
EvidencePackage(
    subject="ProductX",
    predicate="has_capability",
    object_value="realtime-sync",
    object_type="string",
    domain="product",
    ontology_class="Product.capability",
    extraction_method="kip:csv",
    confidence_score=0.95,
    provenance={...},   # serialisable for hgkp.Provenance
)

pkg.to_hgkp_kwargs()  # → dict ready for ApprovalEngine.submit_candidate()
```

### Pipeline Flow

```
PipelineConfig
    │
    ▼
AbstractConnector.fetch()        → SourceRecord (async generator)
    │
    ▼
AbstractExtractor.extract()      → ExtractionResult
    │
    ▼
AbstractNormalizer.normalize()   → normalized fields (per-field)
    │
    ▼
AbstractResolver.resolve()       → entity_id (or new ULID if no match)
    │
    ▼
AbstractMapper.map()             → CanonicalRecord
    │
    ▼
EvidencePackage → AbstractKIPStore
```

## Development Conventions

1. **All IDs are ULIDs** — `from python_ulid import ULID; str(ULID())`

2. **UTC naive datetimes** — use `utcnow()` from `kip.domain.enums`. Naive datetime (no tzinfo).

3. **`domain/` has zero external imports** — only `pydantic`, `python_ulid`, and stdlib. Any other import here is a violation.

4. **Async throughout** — all store, connector, and extractor methods are `async`.

5. **`frozen=True`** on `SourceRecord` and `EvidencePackage` — immutable after creation.

6. **Extras-gated optional deps** — guard imports with a clear `ImportError` message at the top of the relevant file.

7. **Type annotations everywhere** — `mypy --strict` is enforced.

8. **Protocol-based interfaces** — `@runtime_checkable` Protocols for all abstract base types.

9. **structlog** for all logging — `logger = structlog.get_logger(__name__)`.

## MCP Tools (KIPMCPServer)

| Tool | Purpose |
|---|---|
| `list_sources` | List registered pipeline configurations |
| `run_pipeline` | Trigger a pipeline run by name |
| `list_evidence` | Query EvidencePackages by domain |
| `get_pipeline_status` | Check evidence count for a pipeline |

## Testing Strategy

- **Unit tests** (`tests/unit/`) — pure logic. Use `InMemoryKIPStore`. No network, no disk.
- **Integration tests** (`tests/integration/`) — full pipeline from CSV to evidence. Still use `InMemoryKIPStore`.
- **Coverage** — minimum 80% enforced in CI.

Run all tests: `make test`
Run only unit: `make test-unit`

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | For `LLMExtractor` | Anthropic API key |
| `LOG_LEVEL` | No (default: INFO) | structlog level |
| `ENVIRONMENT` | No (default: development) | development / test / production |

## CI/CD

GitHub Actions (`.github/workflows/ci.yml`):
- **lint** — `ruff check` + `ruff format --check`
- **type-check** — `mypy src/kip/`
- **test** — `pytest --cov-fail-under=80`

All jobs run on push to `main`, `develop`, and `claude/**` branches.

## Adding a New Connector

1. Create `src/kip/connectors/my_connector.py` implementing `AbstractConnector`
2. Guard optional imports with a clear `ImportError` message
3. Export from `src/kip/connectors/__init__.py`
4. Write unit tests in `tests/unit/connectors/test_my_connector.py`

## Adding a New Normalizer

1. Create `src/kip/normalization/my_normalizer.py` with `async def normalize(self, value)`
2. Export from `src/kip/normalization/__init__.py`
3. Write unit tests in `tests/unit/normalization/test_my_normalizer.py`

## Integrating with HGKP

```python
from kip import InMemoryKIPStore, PipelineRunner
from kip.integrations.hgkp import HGKPIntegration
from hgkp import ApprovalEngine
from hgkp.stores import InMemoryKnowledgeStore

kip_store = InMemoryKIPStore()
runner = PipelineRunner(kip_store)
result = await runner.run(config)

hgkp_engine = ApprovalEngine(store=InMemoryKnowledgeStore())
integration = HGKPIntegration(engine=hgkp_engine)
assertions = await integration.submit_all(result.evidence_packages)
```
