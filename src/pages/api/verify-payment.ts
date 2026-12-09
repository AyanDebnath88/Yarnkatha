// Verifies a Razorpay Checkout success callback server-side, per Razorpay's
// documented signature formula: HMAC-SHA256(order_id + "|" + payment_id,
// key_secret), using the Web Crypto API so this runs unchanged on both the
// local Node dev server and the Cloudflare Workers runtime in production.
// Only marks an order "verified" when the signature matches; the client
// must never be trusted to self-report a successful payment.
export const prerender = false;

import type { APIRoute } from "astro";
import { getServerEnv } from "../../lib/server-env";

async function hmacSha256Hex(key: string, message: string): Promise<string> {
  const enc = new TextEncoder();
  const cryptoKey = await crypto.subtle.importKey(
    "raw",
    enc.encode(key),
    { name: "HMAC", hash: "SHA-256" },
    false,
    ["sign"]
  );
  const signature = await crypto.subtle.sign("HMAC", cryptoKey, enc.encode(message));
  return Array.from(new Uint8Array(signature))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

export const POST: APIRoute = async ({ request }) => {
  const body = await request.json().catch(() => null);
  const { razorpay_order_id, razorpay_payment_id, razorpay_signature, sku, title, price } = body ?? {};

  const keySecret = getServerEnv("RAZORPAY_KEY_SECRET");

  if (!keySecret || !razorpay_order_id || !razorpay_payment_id || !razorpay_signature) {
    return new Response(JSON.stringify({ verified: false }), {
      status: 400,
      headers: { "Content-Type": "application/json" },
    });
  }

  const expected = await hmacSha256Hex(keySecret, `${razorpay_order_id}|${razorpay_payment_id}`);
  const verified = expected === razorpay_signature;

  if (verified) {
    // Best-effort order log — never let a Sheet outage block a confirmed payment.
    const sheetUrl = getServerEnv("SHEET_WEBHOOK_URL");
    if (sheetUrl) {
      fetch(sheetUrl, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          type: "order",
          sku,
          title,
          price,
          paymentStatus: "paid",
          razorpayOrderId: razorpay_order_id,
          razorpayPaymentId: razorpay_payment_id,
        }),
      }).catch(() => {});
    }
  }

  return new Response(JSON.stringify({ verified }), {
    status: 200,
    headers: { "Content-Type": "application/json" },
  });
};
