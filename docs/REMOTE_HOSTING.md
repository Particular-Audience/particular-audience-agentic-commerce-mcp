# Remote hosting on AWS

This is a guide for an engineer on Romel's team. It covers how to run this MCP server as an HTTP service on AWS, one service per retailer.

There is no Particular Audience hosted public endpoint yet. You run it, or you self-host it. Particular Audience supplies the live credentials and endpoint values. Email hello@particularaudience.com for those values, and for hosted access.

## What you are deploying

The container listens for MCP on streamable HTTP at `/mcp` when `MCP_TRANSPORT=streamable-http`. `GET /healthz` returns 200 and does not call Particular Audience. The process is stateless: each request is independent, so you can run several tasks behind a load balancer without sticky sessions.

The image is `ghcr.io/particular-audience/particular-audience-agentic-commerce-mcp:0.2.3`. It runs as uid 10001 and expects plain HTTP. Put TLS on the load balancer.

The server is single-tenant. One running service holds one retailer's search credentials and one Price Beat retailer id. Do not point two retailers at the same task.

## Recommended setup

Use ECS Fargate behind an Application Load Balancer, with an ACM certificate on the listener.

1. Create a private subnet for the tasks and a public subnet for the load balancer.
2. Request an ACM certificate for the hostname you will publish, for example `mcp.example.com`.
3. Create a Fargate service from the image below. Set the container port to `3000`.
4. Point the target group health check at `GET /healthz`. Expect HTTP 200.
5. Terminate TLS on the listener. Forward HTTP to the tasks.
6. Set `HOST=0.0.0.0`, `PORT=3000`, and `MCP_TRANSPORT=streamable-http`.

Clients then use `https://mcp.example.com/mcp`.

App Runner is the simpler option when you want one service and less networking. It can pull from ECR, attach a custom domain with ACM, and check `/healthz`. Use it for a first retailer or for the public demo. Move to Fargate plus an ALB when you want several retailers behind one shared load balancer, or a WAF in front.

## Image

Pull `ghcr.io/particular-audience/particular-audience-agentic-commerce-mcp:0.2.3`.

The GHCR package may be private. Two ways to get it onto AWS:

- Log in to GHCR with a GitHub token that can read packages, then pull. Store that token in Secrets Manager. A Fargate task can log in at start, but that is awkward.
- Mirror the image into ECR once per release, and point the task at the ECR URI. This is the path to use for Fargate and App Runner.

Mirror:

```bash
aws ecr get-login-password --region ap-southeast-2 | docker login --username AWS --password-stdin <account>.dkr.ecr.ap-southeast-2.amazonaws.com
echo <github-token> | docker login ghcr.io -u <github-user> --password-stdin
docker pull ghcr.io/particular-audience/particular-audience-agentic-commerce-mcp:0.2.3
docker tag ghcr.io/particular-audience/particular-audience-agentic-commerce-mcp:0.2.3 <account>.dkr.ecr.ap-southeast-2.amazonaws.com/particular-audience-agentic-commerce-mcp:0.2.3
docker push <account>.dkr.ecr.ap-southeast-2.amazonaws.com/particular-audience-agentic-commerce-mcp:0.2.3
```

## Environment and secrets

Put every secret in Secrets Manager. Inject them as environment variables on the task or App Runner service. Do not bake them into the image.

Live search needs:

- `CLIENT_ID`
- `CLIENT_SHORTCODE`
- `CLIENT_SECRET`
- `AUTH_ENDPOINT`
- `SEARCH_API_ENDPOINT`

Offers also need:

- `ENABLE_PRICE_BEAT=1`
- `PRICE_BEAT_API_ENDPOINT`
- `PRICE_BEAT_RETAILER`
- `PRICE_BEAT_AUTH` (`none`, `headers`, or `bearer`)
- `PRICE_BEAT_CLIENT_ID` and `PRICE_BEAT_CLIENT_SECRET` when auth is `headers`
- `PRICE_BEAT_BEARER_TOKEN` when auth is `bearer`
- `PRICE_BEAT_ENABLE_COUPONS=1` only when you want the server to retrieve a coupon code

HTTP settings:

- `MCP_TRANSPORT=streamable-http`
- `HOST=0.0.0.0`
- `PORT=3000`
- `LOG_LEVEL=INFO` (or `DEBUG` while you are bringing a retailer up)

Particular Audience supplies all of the live credential and endpoint values. Leave `ATS_MCP_DEMO` unset for a live retailer.

## One service per retailer

Copy the task definition (or the App Runner service) once per retailer. Change only the secret ARN and the service name. A practical name is the retailer shortcode, for example `mcp-acme`.

Shared across retailers: the image, the load balancer, the ACM certificate, and the log group. Not shared: `CLIENT_ID`, `CLIENT_SECRET`, `PRICE_BEAT_RETAILER`, and the other live values.

A path rule on the ALB can send `acme.mcp.example.com` to the Acme service and `beta.mcp.example.com` to the Beta service. Each hostname is still one retailer.

## Health, scale, and logs

Target group health check: HTTP, path `/healthz`, port `3000`, success code `200`. `/healthz` does not require a bearer token, so the load balancer can call it with no secret.

Streamable HTTP is stateless. Set the service desired count above 1 when you need more capacity. Do not enable sticky sessions.

Send container stdout and stderr to CloudWatch Logs. `LOG_LEVEL=INFO` logs a search as status, item count, and latency. It does not log the search body or the result payload. Use `DEBUG` only while debugging, because debug lines are more detailed.

## Inbound auth today

The MCP endpoint is not open by force, and it is not protected by force.

If `MCP_INBOUND_BEARER_TOKEN` is set, SSE and streamable HTTP require `Authorization: Bearer <that token>`. Stdio ignores the variable. `/healthz` does not check it.

If `MCP_INBOUND_BEARER_TOKEN` is unset, `/mcp` accepts unauthenticated calls. That is the default.

This process does not implement OAuth.

For a retailer endpoint that leaves your VPC, do not rely on the default. Set `MCP_INBOUND_BEARER_TOKEN` for a single private client, or put an API key check on the ALB or a WAF in front of it. Add OAuth later if public shopping agents must sign in as themselves. Do not hand the shared bearer token to a public agent.

## Public demo for directories

Smithery and Anthropic's connector directory need a URL they can call without your retailer's secrets.

Run a separate service with only:

- `ATS_MCP_DEMO=1`
- `MCP_TRANSPORT=streamable-http`
- `HOST=0.0.0.0`
- `PORT=3000`

Do not set live credentials on that service. It returns canned products and a non-redeemable demo code. Put a rate limit and a WAF in front of it, because the endpoint is public. Do not reuse that service for a real retailer.

## Registry `remotes` entry

`server.json` lists the PyPI package and the container image. It does not list a remote URL yet, because no public URL exists.

When a hostname is live, add a `remotes` entry and publish a new server version. Do not invent the URL before the service answers `/healthz` and `/mcp`.

```json
"remotes": [
  {
    "type": "streamable-http",
    "url": "https://mcp.example.com/mcp"
  }
]
```

Keep the `packages` entries. The remote is an extra way to connect. Publishing still uses `mcp-publisher` from the release workflow after you tag.

## Checklist

1. Mirror `ghcr.io/particular-audience/particular-audience-agentic-commerce-mcp:0.2.3` into ECR.
2. Store the retailer's live values in Secrets Manager.
3. Create one Fargate or App Runner service for that retailer.
4. Set `MCP_TRANSPORT=streamable-http`, `HOST=0.0.0.0`, `PORT=3000`.
5. Point the health check at `GET /healthz`.
6. Attach an ACM certificate and serve `https://<host>/mcp`.
7. Set `MCP_INBOUND_BEARER_TOKEN`, or put an API key on the ALB or WAF.
8. Send logs to CloudWatch with `LOG_LEVEL=INFO`.
9. For a directory demo, deploy a second service with `ATS_MCP_DEMO=1` and no live secrets.
10. After the URL is live, add `remotes` and cut a new release.

## Cost pointers

Plan on about $105 a month fixed per region for the shared pieces (load balancer, NAT, and baseline logging). Plan on about $19 a month per retailer for one small Fargate task. Plan on about $0.005 per 1,000 MCP calls for the request traffic on top of that. App Runner for a single quiet retailer is usually the lower of the two until you add the shared load balancer.
