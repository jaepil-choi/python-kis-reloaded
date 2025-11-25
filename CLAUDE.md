# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Python-KIS-Reloaded is a fork of [python-kis](https://github.com/Soju06/python-kis), a community library for Korea Investment & Securities (한국투자증권) Open Trading API.

**Objective**: The original python-kis lacks complete API endpoints. This repository aims to build a more complete wrapper that covers all major KIS API endpoints in an easy-to-use interface.

The library provides a fully-typed Python interface for stock trading, real-time market data, and account management for both domestic (KRX) and foreign markets.

## Learning Note

The maintainer is learning the internals of python-kis. When analyzing source code, explain the architecture and design patterns step by step. python-kis has well-designed patterns worth understanding thoroughly.

## Development Environment

- **OS**: Windows with PowerShell terminal (use PowerShell-compatible commands, not Linux/Unix)
- **Package Manager**: uv - always run Python with `uv run python ...`

## Build & Development Commands

```powershell
# Install dependencies
uv sync

# Run tests
uv run python tests/main.py

# Run a specific script
uv run python <script.py>
```

## API Documentation

Official KIS RESTful API documents are located in `docs/references/parsed_sheets/`. Always refer to these guides when implementing or modifying API functionality.

## Architecture

### Core Entry Point
- **`pykis/kis.py`** - `PyKis` class: Main client managing authentication, HTTP sessions, WebSocket connections, and rate limiting

### Scope Pattern (High-Level API)
The library uses a scope pattern for clean API access:
```python
kis = PyKis(...)
account = kis.account()      # KisAccount scope - balance, orders, P&L
stock = kis.stock("NVDA")    # KisStock scope - quotes, charts, trading
```

Scopes are defined in `pykis/scope/` and combine multiple adapters to provide unified interfaces.

### Adapter Pattern
Capabilities are separated into reusable mixins in `pykis/adapter/`:
- `account/` - Balance queries, ordering capabilities
- `account_product/` - Product-specific account operations
- `product/` - Quote capabilities
- `websocket/` - Real-time subscription capabilities

### API Module Structure (`pykis/api/`)
- `auth/` - Token management, WebSocket authentication
- `account/` - Balance, orders, pending orders, P&L
- `stock/` - Quotes, charts, order books, trading hours
- `websocket/` - Real-time subscriptions (prices, order books, executions)
- `base/` - Protocol definitions

### Client Infrastructure (`pykis/client/`)
- `auth.py` - `KisAuth`: Credentials management
- `appkey.py` - `KisKey`: API key wrapper with request signing
- `websocket.py` - `KisWebsocketClient`: Auto-reconnecting WebSocket with subscription recovery
- `object.py` - `KisObjectBase`: Base class for all KIS objects
- `exceptions.py` - `KisHTTPError`, `KisAPIError`

### Response System (`pykis/responses/`)
- Dynamic JSON-to-typed-object transformation via `KisObject.transform_()`
- Full type safety with IDE autocomplete support

### Event System (`pykis/event/`)
- `KisEventHandler` for publish-subscribe pattern
- Reference-counted subscription management (GC-integrated)
- Filters for selective event processing

## Key Patterns

1. **Dual-Domain Support**: Separate handling for real vs virtual (paper) trading domains with independent sessions and rate limiters

2. **Protocol-Based Design**: Extensive use of Python protocols (`KisAccountProtocol`, `KisProductProtocol`) for structural subtyping

3. **Thread-Safe Token Management**: `@thread_safe` decorator, automatic token refresh with 10-minute buffer

4. **Rate Limiting**: Per-domain rate limiters with blocking callbacks

## Important Files

- `pykis/__env__.py` - Version, URLs, rate limit constants
- `pykis/types.py` - Type definitions
- `pykis/exceptions.py` - Custom exceptions

## Language

Code uses English naming conventions. Comments and documentation may be in Korean (한국어) as this is a Korean securities API library.
