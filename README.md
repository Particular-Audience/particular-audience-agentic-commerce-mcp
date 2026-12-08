# Particular Audience Agentic Commerce MCP

<!-- mcp-name: io.github.Particular-Audience/particular-audience-agentic-commerce -->

The hybrid Particular Audience MCP for shopping agents: Adaptive Transformer Search (ATS) product search plus offers through one endpoint. The offer tools cover offer prices, price beat and price match, and supplier-funded offers.

ATS is Particular Audience's search engine. For search only, use the specialist ATS MCP: [adaptive-transformer-search-mcp](https://github.com/Particular-Audience/adaptive-transformer-search-mcp).

The tools are named `check_price_beat` and `issue_price_beat_coupon` after the Price Beat product. They cover all three uses. The offer tools return an offer or no offer. Particular Audience decides eligibility and pricing. This server relays that result and, when asked, retrieves a preloaded code. It does not invent a discount, and it does not apply one. The retailer checkout redeems the code.

Demo mode needs no credentials. Search returns illustrative products on `example.com`. `check_price_beat` and `issue_price_beat_coupon` stay on that canned path and do not call the Particular Audience API.

```bash
ATS_MCP_DEMO=1 uvx particular-audience-agentic-commerce-mcp
```

## Get access

Demo mode works with no setup. There is no Particular Audience hosted public endpoint yet. Run this server locally, or self-host it. For live search or offers on your catalogue, email hello@particularaudience.com. Particular Audience supplies your CLIENT_ID, CLIENT_SHORTCODE and CLIENT_SECRET, the endpoints, and the Price Beat retailer settings. Hosted access comes through that same address.

From a checkout of this repository, before the package is on PyPI:

```bash
ATS_MCP_DEMO=1 uv run particular-audience-agentic-commerce-mcp
```

Call the tools in this order:

1. `search`, `filtered_search`, or `sorted_search` to find products.
2. `check_price_beat` with the product URL. In demo mode the product id or SKU also works.
3. `issue_price_beat_coupon` only when `offer_state` is `approved` and the user wants a code.
4. Checkout submits the code through ACP or UCP `discounts.codes`, or the retailer's own coupon field. The agent does not apply or redeem it.

If a tool returns `no_offer`, `issued: false`, or an error, tell the user there is no discount and stop. Do not make up a price or a code.

Demo products, default currency USD. Every demo currency is illustrative. Pass optional `currency` (ISO 4217) or `locale` to label the same amounts. Live mode returns the backend payload as-is and does not convert currency. The ids, URLs, and amounts below are fixed. The labels show the three offer uses: `DEMO-SELF` is an offer price, `DEMO-BEAT` is a price beat, and `DEMO-CAPPED` is a capped offer, such as a supplier-funded one. `DEMO-NO-OFFER` is no offer. The response does not name which use it is.

| Id | URL | `check_price_beat` result |
| --- | --- | --- |
| `DEMO-SELF` | `https://example.com/products/self-discount` | Offer price. Approved. `price` 100, `discountedPrice` 95, `bestPrice` omitted. Coupon `DEMO-PB-SLF1`. |
| `DEMO-BEAT` | `https://example.com/products/beat-sku` | Price beat. Approved. `price` 119, `bestPrice` 112, `discountedPrice` 111.9. Coupon `DEMO-PB-BEA1`. |
| `DEMO-CAPPED` | `https://example.com/products/capped-sku` | Capped offer, such as a supplier-funded offer. Approved. `price` 100, `bestPrice` 80, `discountedPrice` 90. Coupon `DEMO-PB-CAP1`. |
| `DEMO-NO-OFFER` | `https://example.com/products/no-offer-sku` | `no_offer`. No coupon. |

## Example responses (demo mode)

These are the JSON bodies the tools return in demo mode. `checked_at` and a coupon `expires_at` come from the process clock. The coupon example is from the same process, after the approved `check_price_beat` for that product. The 30-minute `expires_at` is a demo value. The code is a simulation and is not redeemable.

### search

`search` with `{"query": "walking shoes"}`. `start` defaults to 0 and `size` defaults to 20.

```json
{
  "results": [
    {
      "demo": true,
      "illustrative": true,
      "id": "DEMO-SELF",
      "sku": "DEMO-SELF",
      "title": "Oak Lane walking shoe",
      "url": "https://example.com/products/self-discount",
      "price": "100.00",
      "currency": "USD",
      "currency_note": "Illustrative demo currency. The amounts are the same example in the requested currency, not a live price and not a converted rate.",
      "query": "walking shoes",
      "applied_filters": [],
      "applied_sort": [],
      "notice": "DEMO: canned Adaptive Transformer Search result. No Particular Audience API was called. Unset ATS_MCP_DEMO and set CLIENT_ID, CLIENT_SHORTCODE, and CLIENT_SECRET for live search. Email hello@particularaudience.com for live access."
    },
    {
      "demo": true,
      "illustrative": true,
      "id": "DEMO-BEAT",
      "sku": "DEMO-BEAT",
      "title": "Harbour merino knit",
      "url": "https://example.com/products/beat-sku",
      "price": "119.00",
      "currency": "USD",
      "currency_note": "Illustrative demo currency. The amounts are the same example in the requested currency, not a live price and not a converted rate.",
      "query": "walking shoes",
      "applied_filters": [],
      "applied_sort": [],
      "notice": "DEMO: canned Adaptive Transformer Search result. No Particular Audience API was called. Unset ATS_MCP_DEMO and set CLIENT_ID, CLIENT_SHORTCODE, and CLIENT_SECRET for live search. Email hello@particularaudience.com for live access."
    },
    {
      "demo": true,
      "illustrative": true,
      "id": "DEMO-CAPPED",
      "sku": "DEMO-CAPPED",
      "title": "City commuter pack",
      "url": "https://example.com/products/capped-sku",
      "price": "100.00",
      "currency": "USD",
      "currency_note": "Illustrative demo currency. The amounts are the same example in the requested currency, not a live price and not a converted rate.",
      "query": "walking shoes",
      "applied_filters": [],
      "applied_sort": [],
      "notice": "DEMO: canned Adaptive Transformer Search result. No Particular Audience API was called. Unset ATS_MCP_DEMO and set CLIENT_ID, CLIENT_SHORTCODE, and CLIENT_SECRET for live search. Email hello@particularaudience.com for live access."
    },
    {
      "demo": true,
      "illustrative": true,
      "id": "DEMO-NO-OFFER",
      "sku": "DEMO-NO-OFFER",
      "title": "Washed linen shirt",
      "url": "https://example.com/products/no-offer-sku",
      "price": "89.00",
      "currency": "USD",
      "currency_note": "Illustrative demo currency. The amounts are the same example in the requested currency, not a live price and not a converted rate.",
      "query": "walking shoes",
      "applied_filters": [],
      "applied_sort": [],
      "notice": "DEMO: canned Adaptive Transformer Search result. No Particular Audience API was called. Unset ATS_MCP_DEMO and set CLIENT_ID, CLIENT_SHORTCODE, and CLIENT_SECRET for live search. Email hello@particularaudience.com for live access."
    }
  ],
  "pagination": {
    "current_page": 1,
    "total_pages": 1,
    "total_results": 4,
    "page_size": 20
  },
  "aggregations": {
    "demo": true,
    "illustrative": true,
    "notice": "DEMO: canned Adaptive Transformer Search result. No Particular Audience API was called. Unset ATS_MCP_DEMO and set CLIENT_ID, CLIENT_SHORTCODE, and CLIENT_SECRET for live search. Prices are illustrative. Filters and sort are not applied to this catalogue. Illustrative demo currency. The amounts are the same example in the requested currency, not a live price and not a converted rate. Email hello@particularaudience.com for live access.",
    "query": "walking shoes",
    "currency": "USD",
    "currency_note": "Illustrative demo currency. The amounts are the same example in the requested currency, not a live price and not a converted rate.",
    "next_tool": "check_price_beat"
  },
  "suggestions": [
    "DEMO: illustrative catalogue, not a live search"
  ],
  "redirect_url": null,
  "execution_time_ms": 0
}
```

### check_price_beat approved

`check_price_beat` with `{"product_url": "https://example.com/products/beat-sku"}`.

```json
{
  "offer_state": "approved",
  "product_url": "https://example.com/products/beat-sku",
  "sku": "DEMO-BEAT",
  "requested_sku": null,
  "retailer": "demo",
  "price": "119",
  "bestPrice": "112",
  "discountedPrice": "111.9",
  "discount_amount": "7.1",
  "amount_units": "unconfirmed_api_units",
  "currency": "USD",
  "currency_note": "Illustrative demo currency. The amounts are the same example in the requested currency, not a live price and not a converted rate.",
  "scope": "product_url",
  "expires_at": null,
  "coupon_eligible": true,
  "reason": "Illustrative approved offer. The demo backend reported discountedPrice below price. bestPrice is metadata only.",
  "rationale": "SIMULATION: canned offer result. No Particular Audience API was called. Illustrative approved offer. The demo backend reported discountedPrice below price. bestPrice is metadata only.",
  "checked_at": "2026-12-08T18:07:14+00:00",
  "simulation": true,
  "notice": "SIMULATION: canned offer result. No Particular Audience API was called. Illustrative demo currency. The amounts are the same example in the requested currency, not a live price and not a converted rate. Email hello@particularaudience.com for live access.",
  "submission_state": "not_submitted",
  "application_state": "not_applied",
  "agent_redeems": false,
  "merchant_of_record": "retailer",
  "submission_note": "A returned code is submitted, not applied. Only the retailer checkout confirms the discount, including ACP or UCP discounts.applied. The agent must not redeem the code. The retailer is merchant of record."
}
```

### check_price_beat no_offer

`check_price_beat` with `{"product_url": "https://example.com/products/no-offer-sku"}`.

```json
{
  "offer_state": "no_offer",
  "product_url": "https://example.com/products/no-offer-sku",
  "sku": "DEMO-NO-OFFER",
  "requested_sku": null,
  "retailer": "demo",
  "price": "89",
  "bestPrice": null,
  "discountedPrice": null,
  "discount_amount": null,
  "amount_units": null,
  "currency": "USD",
  "currency_note": "Illustrative demo currency. The amounts are the same example in the requested currency, not a live price and not a converted rate.",
  "scope": null,
  "expires_at": null,
  "coupon_eligible": false,
  "reason": "Illustrative no-offer. The demo backend did not approve a discount. Do not invent one.",
  "rationale": "SIMULATION: canned offer result. No Particular Audience API was called. Illustrative no-offer. The demo backend did not approve a discount. Do not invent one.",
  "checked_at": "2026-12-08T18:07:14+00:00",
  "simulation": true,
  "notice": "SIMULATION: canned offer result. No Particular Audience API was called. Illustrative demo currency. The amounts are the same example in the requested currency, not a live price and not a converted rate. Email hello@particularaudience.com for live access.",
  "submission_state": "not_submitted",
  "application_state": "not_applied",
  "agent_redeems": false,
  "merchant_of_record": "retailer",
  "submission_note": "A returned code is submitted, not applied. Only the retailer checkout confirms the discount, including ACP or UCP discounts.applied. The agent must not redeem the code. The retailer is merchant of record."
}
```

### issue_price_beat_coupon

`issue_price_beat_coupon` with `{"product_url": "https://example.com/products/beat-sku", "customer_id": "demo-customer"}`, after the approved check above.

```json
{
  "issued": true,
  "code": 0,
  "payload": "DEMO-PB-BEA1",
  "type": 1,
  "amount": "7.1",
  "amount_units": "unconfirmed_api_units",
  "currency": "USD",
  "expires_at": "2026-12-08T18:37:14+00:00",
  "validity_window": "30 minutes",
  "validity_note": "Illustrative demo value. Not a live expiry. The code is a simulation and is non-redeemable.",
  "code_redeemable": false,
  "binding": {
    "product_url": "https://example.com/products/beat-sku",
    "sku": "DEMO-BEAT",
    "retailer": "demo",
    "amount": "7.1",
    "currency": "USD",
    "expires_at": "2026-12-08T18:37:14+00:00",
    "scope": "product_url"
  },
  "offer_state": "approved",
  "submission_state": "not_submitted",
  "application_state": "not_applied",
  "simulation": true,
  "rationale": "SIMULATION: canned offer result. No Particular Audience API was called. Fake code DEMO-PB-BEA1 is a simulation and is non-redeemable. The 30-minute validity is an illustrative demo value, not a live expiry. Do not present it as a real discount code. A returned code is submitted, not applied. Only the retailer checkout confirms the discount, including ACP or UCP discounts.applied. The agent must not redeem the code. The retailer is merchant of record.",
  "submit_via": [
    "acp.discounts.codes",
    "ucp.discounts.codes",
    "retailer_checkout"
  ],
  "agent_redeems": false,
  "merchant_of_record": "retailer"
}
```

## Install

Python 3.11 or newer. The package name is `particular-audience-agentic-commerce-mcp`. Install it with [uv](https://docs.astral.sh/uv/). `uvx` runs the console script without a clone. This is Python, so `npx` does not apply.

The default transport is stdio: the process speaks MCP on stdin and stdout, and logs go to stderr.

`uvx` works for live mode once version 0.2.0 or newer is on PyPI. Live mode is the default, with `ATS_MCP_DEMO` unset. The process exits with an error if `CLIENT_ID`, `CLIENT_SHORTCODE`, or `CLIENT_SECRET` is missing.

```bash
CLIENT_ID="your_client_id" CLIENT_SHORTCODE="your_client_shortcode" CLIENT_SECRET="your_client_secret" AUTH_ENDPOINT="https://your-auth-endpoint.example.com" SEARCH_API_ENDPOINT="https://your-search-api.example.com" uvx particular-audience-agentic-commerce-mcp
```

### Docker

The image runs as uid 10001, builds with no secrets, and defaults to stdio. Pass `-i` so the client can write to the server's stdin. After the `v0.2.4` image is published:

```bash
docker run -i --rm -e ATS_MCP_DEMO=1 ghcr.io/particular-audience/particular-audience-agentic-commerce-mcp:0.2.4
```

From this repository:

```bash
docker build -t particular-audience-agentic-commerce-mcp . && docker run -i --rm -e ATS_MCP_DEMO=1 particular-audience-agentic-commerce-mcp
```

Live container, stdio:

```bash
docker run -i --rm --env-file .env ghcr.io/particular-audience/particular-audience-agentic-commerce-mcp:0.2.4
```

SSE and streamable HTTP are optional. `HOST` defaults to `127.0.0.1`. Set `HOST=0.0.0.0` when a container should publish the port. `PORT` applies to both HTTP transports. `MESSAGE_PATH` is read only when `MCP_TRANSPORT=sse`. Streamable HTTP is served at `/mcp`. Set `MCP_INBOUND_BEARER_TOKEN` to require `Authorization: Bearer <token>` on SSE and streamable HTTP. Stdio ignores that variable. Leave it unset to allow unauthenticated HTTP, which is appropriate only on localhost.

```bash
docker run --rm -p 3000:3000 -e MCP_TRANSPORT=sse -e ATS_MCP_DEMO=1 -e PORT=3000 ghcr.io/particular-audience/particular-audience-agentic-commerce-mcp:0.2.4
```

A Docker client uses the same `mcpServers` entry as below, with `command` set to `docker` and `args` set to `run`, `-i`, `--rm`, the `-e` flags, and `ghcr.io/particular-audience/particular-audience-agentic-commerce-mcp:0.2.4`.

## Client configuration

One `mcpServers` entry. The server name is `particular-audience-agentic-commerce`. For a demo with no credentials, set `ATS_MCP_DEMO` to `1` and omit the five live variables. Quit and relaunch the client after saving.

```json
{
  "mcpServers": {
    "particular-audience-agentic-commerce": {
      "command": "uvx",
      "args": ["particular-audience-agentic-commerce-mcp"],
      "env": {
        "MCP_TRANSPORT": "stdio",
        "CLIENT_ID": "your_client_id",
        "CLIENT_SHORTCODE": "your_client_shortcode",
        "CLIENT_SECRET": "your_client_secret",
        "AUTH_ENDPOINT": "https://your-auth-endpoint.example.com",
        "SEARCH_API_ENDPOINT": "https://your-search-api.example.com"
      }
    }
  }
}
```

Where each client keeps that file:

- Claude Desktop: `~/Library/Application Support/Claude/claude_desktop_config.json` on macOS, `%APPDATA%\Claude\claude_desktop_config.json` on Windows, `~/.config/Claude/claude_desktop_config.json` on Linux. Logs: `~/Library/Logs/Claude/mcp-server-particular-audience-agentic-commerce.log`.
- Cursor: `~/.cursor/mcp.json`, or `.cursor/mcp.json` in a project.
- VS Code: `.vscode/mcp.json`. The top-level key is `servers` rather than `mcpServers`, and the entry includes `"type": "stdio"`. The command, args, and env are the same.

## Environment variables

| Variable | When | Default | Purpose |
| --- | --- | --- | --- |
| `ATS_MCP_DEMO` | optional | unset | `1`, `true`, `yes`, or `on` starts without credentials and returns canned results marked demo. Any other value is live mode. |
| `MCP_TRANSPORT` | optional | `stdio` | `stdio`, `sse`, or `streamable-http`. |
| `CLIENT_ID` | live | | Particular Audience client / website id. |
| `CLIENT_SHORTCODE` | live | | Client shortcode sent with each search. |
| `CLIENT_SECRET` | live | | Client secret for the token request. |
| `AUTH_ENDPOINT` | live search | | Token endpoint. |
| `SEARCH_API_ENDPOINT` | live search | | Search endpoint. |
| `HOST` | HTTP only | `127.0.0.1` | Bind address for SSE and streamable HTTP. Use `0.0.0.0` to publish a container port. |
| `PORT` | HTTP only | `3000` | Bind port for SSE and streamable HTTP. |
| `MESSAGE_PATH` | SSE only | `/mcp/messages/` | Path for SSE POST messages. Streamable HTTP stays on `/mcp`. |
| `MCP_INBOUND_BEARER_TOKEN` | HTTP only | unset | When set, SSE and streamable HTTP require this bearer token. `GET /healthz` does not. Stdio ignores it. |
| `LOG_LEVEL` | optional | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR`, or `CRITICAL`. Search logs at INFO are status, item count, and latency. |
| `ENABLE_PRICE_BEAT` | optional | off | Register `check_price_beat` when the Price Beat endpoint, retailer, and selected auth are set. |
| `PRICE_BEAT_API_ENDPOINT` | live Price Beat | | Origin for `/price-beat` and `/b2b/coupon`. |
| `PRICE_BEAT_RETAILER` | live Price Beat | | `retailer` / coupon `client` value. Not read from `CLIENT_SHORTCODE`. |
| `PRICE_BEAT_AUTH` | optional | `none` | `none` (public query-string contract), `headers` (`x-client-id` and `x-client-secret`), or `bearer` (a token you supply). |
| `PRICE_BEAT_CLIENT_ID` | `headers` auth | | Price Beat client id. Not `CLIENT_ID`. |
| `PRICE_BEAT_CLIENT_SECRET` | `headers` auth | | Price Beat client secret. Not `CLIENT_SECRET`. |
| `PRICE_BEAT_BEARER_TOKEN` | `bearer` auth | | Pre-issued token. This server does not mint one. |
| `PRICE_BEAT_ENABLE_COUPONS` | optional | off | Register `issue_price_beat_coupon`. Financial write. The documented coupon GET has no auth header. |

A `.env` file in the working directory is loaded when present. See `env.sample`.

## Hosting in production

A step by step AWS guide for Romel's team is in [docs/REMOTE_HOSTING.md](docs/REMOTE_HOSTING.md).

This server is single-tenant. Run one deployment per retailer. That process holds one retailer's search credentials and one Price Beat retailer id. Do not point two retailers at the same process.

Live mode needs `CLIENT_ID`, `CLIENT_SHORTCODE`, `CLIENT_SECRET`, `AUTH_ENDPOINT`, and `SEARCH_API_ENDPOINT`. Price Beat also needs `ENABLE_PRICE_BEAT`, `PRICE_BEAT_API_ENDPOINT`, and `PRICE_BEAT_RETAILER`. Leave `ATS_MCP_DEMO` unset.

For HTTP, set `MCP_TRANSPORT` to `streamable-http` or `sse`, `HOST` to `0.0.0.0`, and `PORT` (default `3000`). Streamable HTTP is served at `/mcp`. SSE POST messages use `MESSAGE_PATH` (default `/mcp/messages/`). `GET /healthz` returns 200 and does not call Particular Audience. Terminate TLS at the load balancer. The process speaks plain HTTP behind it. When `HOST` is not loopback, DNS rebinding checks are off because the load balancer owns the Host header.

Streamable HTTP is stateless. Add replicas behind the load balancer. Sticky sessions are not required.

Private clients can send `Authorization: Bearer` when `MCP_INBOUND_BEARER_TOKEN` is set. Stdio ignores that variable, and `/healthz` does not require the token. A public shopping agent should not be given that shared secret. Put an open, rate-limited endpoint behind a WAF, or put OAuth in front of this process. This server does not implement OAuth.

`LOG_LEVEL` defaults to `INFO`. At that level a search log line is the HTTP status, the item count, and the latency. The request body and the result payload are not written at INFO.

## Price Beat

The offer tools use the Price Beat product. They cover an offer price, a price beat or price match, and a supplier-funded offer. The response does not say which, or who funds it. DiscoveryOS applies the retailer's pricing rules. `check_price_beat` calls the documented Price Beat endpoint and returns `price`, `bestPrice`, and `discountedPrice`. `offer_state` is `approved` when `price` and `discountedPrice` are present and numeric, including when the offer price is equal to or above the list price. `no_offer` means validation failed: the response was missing or not an object, an amount was negative or not a number, an expiry was not a timestamp, or the caller sku did not match a sku the backend sent. A `discount` field on the body is relayed as `discount_amount`. This server does not compare the prices and does not calculate a discount.

`issue_price_beat_coupon` retrieves a preloaded code for that offer. Live mode leaves it off unless `PRICE_BEAT_ENABLE_COUPONS` is set. Checkout submits the code. This server does not apply the discount. The retailer checkout redeems the code. On an agent-assisted checkout that is ACP `discounts.codes` for ChatGPT or UCP `discounts.codes` for Google. The same code can go through the retailer's own site or app.

Request paths, the `/coupon` heading versus `/b2b/coupon`, the `d=180` sample, currency and unit scale, `mark_as_used`, and Trade Media co-funding are in [docs/backend-contract.md](docs/backend-contract.md).

`server.json` is the manifest for the official MCP registry. The registry name is `io.github.Particular-Audience/particular-audience-agentic-commerce` because that schema requires a namespace and the GitHub organization login is `Particular-Audience`. `smithery.yaml` is the stdio start command for Smithery. Smithery submission is still a separate step. The tag workflow publishes `server.json` after PyPI and the image.

## Listed on Glama

[![Particular Audience Agentic Commerce MCP server](https://glama.ai/mcp/servers/Particular-Audience/particular-audience-agentic-commerce-mcp/badges/score.svg)](https://glama.ai/mcp/servers/Particular-Audience/particular-audience-agentic-commerce-mcp)

You can browse the tools, check the quality score and test the server online with MCP Inspector from the Glama listing.

### Glama

`glama.json` names this server `particular-audience-agentic-commerce` and names the GitHub user who can claim it (`jameswstaylor`). Add this repository as its own Glama server. [adaptive-transformer-search-mcp](https://github.com/Particular-Audience/adaptive-transformer-search-mcp) is the specialist ATS-only MCP, a different server.

Glama builds the server and runs `initialize`, `tools/list`, `resources/list`, and `prompts/list` with no real secrets. Set `ATS_MCP_DEMO=1` in the Dockerfile admin environment so that check can start the process. Keep `MCP_TRANSPORT` at `stdio` (the default). Do not put live credentials in the build. After the build test passes, use Make Release on Glama. That release is separate from the git tag below.

If the admin form asks for build steps instead of this repository's Dockerfile, use `pip install .` and command `particular-audience-agentic-commerce-mcp`, with `ATS_MCP_DEMO=1`.

### Releasing

Publishing is manual. Nothing in this repo is published by a pull request. On a tag named `v` plus the `pyproject.toml` version (for this release, `v0.2.4`), `.github/workflows/release.yml` publishes without committed secrets:

- Pushes `ghcr.io/particular-audience/particular-audience-agentic-commerce-mcp:<version>` and `:latest` using `GITHUB_TOKEN`.
- Builds the sdist and wheel with `uv build` and uploads them to PyPI with [trusted publishing](https://docs.pypi.org/trusted-publishers/) (OIDC). The PyPI project name is `particular-audience-agentic-commerce-mcp`.
- Then runs `mcp-publisher login github-oidc` and `mcp-publisher publish` for `server.json`. If that step fails, the PyPI release and the image stay published.

Repo settings required before the first tag:

1. GitHub, Settings, Environments: create an environment named `pypi`. Do not add secrets. The release job's `environment: pypi` must match the PyPI publisher.
2. PyPI, Account settings, Publishing: add a pending publisher for a project that does not exist yet:
   - PyPI project name: `particular-audience-agentic-commerce-mcp`
   - Owner: `Particular-Audience`
   - Repository name: `particular-audience-agentic-commerce-mcp`
   - Workflow name: `release.yml`
   - Environment name: `pypi`
3. The release jobs set their own permissions (`packages: write` for the image, `id-token: write` for PyPI and the registry). The repository Actions default can stay read-only. No personal access token is stored in the repo.
4. After the first image push, open the `particular-audience-agentic-commerce-mcp` package on ghcr.io and set the visibility to public if `docker pull` should work without a login.

Then push the tag `v0.2.4`. The workflow rejects a tag that does not match `project.version`.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).

The tree was imported from the public repository [Particular-Audience/adaptive-transformer-search-mcp](https://github.com/Particular-Audience/adaptive-transformer-search-mcp) at commit [`09c8f09`](https://github.com/Particular-Audience/adaptive-transformer-search-mcp/commit/09c8f0945f2079e466868b7933acdf7a1cb6cec6) on branch `release/v0.2.0` (pull request 10). That repository remains the specialist ATS-only MCP. This repository is maintained independently. The original project is MIT licensed.
