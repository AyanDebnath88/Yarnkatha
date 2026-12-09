import { env } from "cloudflare:workers";

/**
 * Reads a server-only env var: the Cloudflare Workers runtime binding first
 * (production Pages deploy and local `astro dev` under @astrojs/cloudflare,
 * which polyfills `cloudflare:workers`), falling back to Vite's
 * import.meta.env for any other context. Only call this from a route with
 * `export const prerender = false` — never from a prerendered page, and
 * never expose the return value to client-side JS.
 */
export function getServerEnv(key: string): string | undefined {
  const bound = (env as Record<string, string | undefined>)[key];
  return bound ?? (import.meta.env[key] as string | undefined);
}
