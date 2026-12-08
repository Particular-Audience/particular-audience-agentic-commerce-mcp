# Changelog

## 0.2.4

- List only the PyPI package in `server.json`. The GHCR image stays in the release workflow and is not sent to the registry while it is private.
- Add tool annotations for search, `check_price_beat`, and `issue_price_beat_coupon`. Add `.mcp.json` and a Glama score badge.

## 0.2.3

- Drop the `version` field from the OCI package in `server.json`. The image tag in `identifier` is the version (`ghcr.io/particular-audience/particular-audience-agentic-commerce-mcp:0.2.3`).
- Add [docs/REMOTE_HOSTING.md](docs/REMOTE_HOSTING.md) for hosting the HTTP server on AWS.

## 0.2.2

- Use the registry name `io.github.Particular-Audience/particular-audience-agentic-commerce` in `server.json`, the README ownership marker, and the image label. The GitHub organization login is `Particular-Audience`, which is the namespace OIDC can publish.
- Tell testers to email hello@particularaudience.com for live access, in the README, the demo notices, and the missing-credentials error.

## 0.2.1

- Add the MCP registry ownership marker to the README and an OCI image label plus a `server.json` OCI package pinned to `0.2.1`.
- Add `GET /healthz` for the HTTP transports. It returns 200 and does not call the backend. The image health check uses it when the transport is not stdio.
- Run streamable HTTP stateless so replicas do not need sticky sessions.
- Move blocking search and Price Beat HTTP calls off the event loop with `asyncio.to_thread`. Timeouts and the search 401 retry stay the same. Price Beat remains a relay.
- Log search completions as status, item count, and latency. `LOG_LEVEL` selects the log level. Full search bodies are not logged at INFO.
- Document production hosting: one deployment per retailer, HTTP paths, TLS at the load balancer, bearer or an edge in front of public agents.
- After PyPI and GHCR publish, the release workflow tries `mcp-publisher` with GitHub OIDC. A registry failure leaves the package and image published.

## 0.2.0

- Publish this tree from [particular-audience-agentic-commerce-mcp](https://github.com/Particular-Audience/particular-audience-agentic-commerce-mcp). The tree was imported from the public [adaptive-transformer-search-mcp](https://github.com/Particular-Audience/adaptive-transformer-search-mcp) commit `09c8f09` (`release/v0.2.0`). The MCP server name is `particular-audience-agentic-commerce`. Tool names are unchanged. Price Beat stays a relay with input validation only.
- Add demo mode (`ATS_MCP_DEMO=1`). The server starts without `CLIENT_ID`, `CLIENT_SHORTCODE`, and `CLIENT_SECRET`, registers the same `search`, `filtered_search`, and `sorted_search` tools and resources, and returns an illustrative catalogue marked `demo`. Live mode still requires those three variables and exits with a clear error when any are missing.
- Select the transport with `MCP_TRANSPORT=stdio` or `MCP_TRANSPORT=sse`. The default is stdio. `HOST`, `PORT`, and `MESSAGE_PATH` are applied only for SSE.
- Publish the distribution as `particular-audience-agentic-commerce-mcp` with a `particular-audience-agentic-commerce-mcp` console script, so `uvx particular-audience-agentic-commerce-mcp` works after a PyPI release.
- Run the container as a non-root user, default it to stdio, and build it without secrets.
- Add `glama.json` so the Glama listing can be claimed, and a tag workflow that pushes `ghcr.io/particular-audience/particular-audience-agentic-commerce-mcp` and publishes to PyPI with trusted publishing.
- Drop unused dependencies (`fastembed`, `mcp-use`, `gql`, `requests-toolbelt`). `fastembed` pulled a large ONNX runtime that the server never imported.
- Pass the startup auth check into the FastMCP constructor. It was previously assigned after FastMCP had already copied its lifespan, so the check never ran. Demo mode skips it. A failed live check is logged and does not stop the process.
- Demo search returns several illustrative `example.com` products that chain by id into `check_price_beat`, including a self-discount of 100 to 95. Demo coupons are fake `DEMO-PB-XXXX` codes, non-redeemable, with a 30-minute validity labelled as a demo value. Optional `currency` and `locale` reprice that example; the default is USD and the label is illustrative. Live responses are passed through.
- Tool descriptions state when to call each tool, what to pass, what to tell the user, and that checkout submits a code via ACP or UCP `discounts.codes` or the retailer site. `no_offer` and errors tell the agent not to invent a discount.
- Add `MCP_TRANSPORT=streamable-http` beside stdio and SSE. HTTP binds to `127.0.0.1` unless `HOST` is set. `MCP_INBOUND_BEARER_TOKEN` optionally requires a bearer token on SSE and streamable HTTP.
- Add `server.json` for the official MCP registry and `smithery.yaml` for a stdio Smithery start. They are not submitted by this repository.
- Add `check_price_beat` as a relay of the documented Price Beat response (`price`, `bestPrice`, `discountedPrice`) with `offer_state` `approved` or `no_offer`. The server does not infer beat, match, or affirm, does not compare prices, and does not calculate a discount. `issue_price_beat_coupon` sends `d` only when the backend included a discount amount.
- Add `issue_price_beat_coupon`, off unless `PRICE_BEAT_ENABLE_COUPONS` is on. It returns the documented coupon `payload` when `code` is 0. The code is submitted, not applied. Search reads the documented `payload.result` list.

## 0.1.0

- Initial MCP server for Particular Audience Adaptive Transformer Search.
