# Price Beat backend contract

This note is for people wiring the live Price Beat and coupon calls. Shopping agents do not need it. The server validates the response and relays it. DiscoveryOS decides eligibility.

Sources:

- [Price Beat](https://docs.particularaudience.com/Price%20Beat/API/price-beat)
- [Coupon](https://docs.particularaudience.com/Price%20Beat/API/coupon)
- [Purchase event](https://docs.particularaudience.com/events/event-purchases)

## Price Beat request and response

Documented request: `GET /price-beat?retailer=CLIENT_SHORTCODE&url=PRODUCT_PAGE_URL`.

Documented response:

```json
{"price": 1795, "bestPrice": 1616, "discountedPrice": 1615}
```

`price` is the recorded feed price. `bestPrice` is the cheapest competitor price. `discountedPrice` is the price from the business rules. The tool returns those names and does not compare them.

`offer_state` is `approved` when `price` and `discountedPrice` are present and numeric. That includes an offer price equal to or above the list price. `no_offer` is a validation failure: the response is missing, not an object, an amount is negative or not a number, an expiry value is not a timestamp, or the caller sku does not match a sku the backend sent. A `discount` field on the body is relayed as `discount_amount`. This server does not calculate one from the two prices.

Validation is the whole local decision. The server does not classify beat, match, affirm, or hold, does not turn an offer at or above the list price into `no_offer`, does not apply a stale-price rule, does not compute a discount, and does not have an affirm_only mode.

## Coupon path: `/b2b/coupon` and the `/coupon` heading

Documented coupon request, which the widget uses for the required discount amount: `GET /b2b/coupon?d=DISCOUNT&client=CLIENT_SHORTCODE&c=CUSTOMER_ID`.

The coupon page heading also names the endpoint `/coupon`. This server calls the path in the fetch example, `/b2b/coupon`.

Documented success response:

```json
{"code": 0, "payload": "COUPON_CODE", "type": 1}
```

`code` is the status. `payload` is the preloaded coupon string. Particular Audience stores those coupons, from the retailer's coupon API or a bulk upload, and returns one for the widget to place in the site's coupon field. `issue_price_beat_coupon` does the same retrieval and does not invent a code. It is off unless `PRICE_BEAT_ENABLE_COUPONS` is set. The result is submitted, not applied: the retailer checkout validates the code, applies the discount, and records the redemption.

## `d=180` and unit scale

The coupon page describes `d` as the discount to apply, with an example of $10 plus $20 requested as $30. The only numeric request sample is `d=180`, which equals `1795 - 1615`.

This server does not subtract those prices. It sends `d` only when the Price Beat body included a discount amount, and it does not rescale it.

Currency is not in the price-beat sample. The product feed stores a competitor amount discount in the smallest currency unit, and describes a self-discount amount as a currency value. Those statements are not the same, so unit conversion stays out of this server. A relayed discount is labelled `unconfirmed_api_units`.

## `mark_as_used`

After a completed purchase, the purchase event can include `priceBeatPromotions`. Unless the Particular Audience JavaScript tag is on the confirmation page, the retailer calls `GET https://extension.api.similarinc.com/b2b/coupon/mark_as_used?code=CODE&client=CLIENT_ID`. This server does not make that call. It belongs to the purchase confirmation step.

## Trade Media co-funding

Trade Media co-funding is calculated after confirmed redemptions at the agreed percentage and settled retrospectively. This server does not calculate it.

## Auth samples

The published Price Beat and coupon samples include no auth header. `PRICE_BEAT_AUTH` defaults to `none`. Search calls are separate: they use `Authorization: Bearer` from `POST /connect/token` with `grant_type=client_credentials`, and `POST /v1.4/search` with `website_id`, `q`, `client`, `start`, and `size`. The search body field `result` is the product list. This server sends `CLIENT_ID` as `website_id` and `CLIENT_SHORTCODE` as `client`. Search credentials are not sent on Price Beat requests. `PRICE_BEAT_RETAILER` is not read from `CLIENT_SHORTCODE`.
