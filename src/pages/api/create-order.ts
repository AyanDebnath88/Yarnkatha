// Creates a Razorpay Order for one product and returns its id + public key
// to the browser, which then opens Razorpay's own Checkout.js modal. The
// key secret never leaves this endpoint. Returns { configured: false } —
// not an error — when Ayan hasn't added his Razorpay keys yet, so the
// product page can fall back to the existing WhatsApp order flow.
export const prerender = false;

import type { APIRoute } from "astro";
import { getCollection } from "astro:content";
import { getServerEnv } from "../../lib/server-env";

export const POST: APIRoute = async ({ request }) => {
  const body = await request.json().catch(() => null);
  const sku = body?.sku;

  if (!sku) {
    return new Response(JSON.stringify({ error: "Missing sku" }), {
      status: 400,
      headers: { "Content-Type": "application/json" },
    });
  }

  // The amount is never trusted from the client — it's looked up from the
  // product catalog server-side, so tampering with the button's data-price
  // (or calling this endpoint directly) can't buy at an arbitrary price.
  const products = await getCollection("products");
  const product = products.find((p) => p.data.sku === sku);

  if (!product || product.data.status !== "available") {
    return new Response(JSON.stringify({ error: "Product not found or unavailable" }), {
      status: 404,
      headers: { "Content-Type": "application/json" },
    });
  }

  const title = product.data.title;
  const amount = product.data.price;

  const keyId = getServerEnv("RAZORPAY_KEY_ID");
  const keySecret = getServerEnv("RAZORPAY_KEY_SECRET");

  if (!keyId || !keySecret) {
    return new Response(JSON.stringify({ configured: false }), {
      status: 200,
      headers: { "Content-Type": "application/json" },
    });
  }

  const auth = btoa(`${keyId}:${keySecret}`);
  const res = await fetch("https://api.razorpay.com/v1/orders", {
    method: "POST",
    headers: {
      Authorization: `Basic ${auth}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      amount: Math.round(amount * 100), // paise
      currency: "INR",
      receipt: String(sku),
    }),
  });

  const data: Record<string, unknown> = await res.json();

  if (!res.ok) {
    return new Response(JSON.stringify({ configured: true, error: "razorpay_order_failed", detail: data }), {
      status: 502,
      headers: { "Content-Type": "application/json" },
    });
  }

  return new Response(
    JSON.stringify({
      configured: true,
      orderId: data.id,
      keyId,
      amount: data.amount,
      currency: data.currency,
    }),
    { status: 200, headers: { "Content-Type": "application/json" } }
  );
};
