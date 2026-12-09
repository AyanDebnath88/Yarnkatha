// @ts-check
import { defineConfig } from 'astro/config';

import tailwindcss from '@tailwindcss/vite';
import sitemap from '@astrojs/sitemap';
import cloudflare from '@astrojs/cloudflare';

// https://astro.build/config
export default defineConfig({
  site: 'https://yarnkatha.com',
  // Everything still prerenders to static HTML by default; only
  // `export const prerender = false` routes (the Razorpay checkout
  // endpoints under src/pages/api/) run as Cloudflare Pages Functions.
  adapter: cloudflare(),
  integrations: [sitemap()],
  vite: {
    plugins: [tailwindcss()]
  }
});