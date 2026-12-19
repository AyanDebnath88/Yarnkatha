import type { CollectionEntry } from "astro:content";

export const CATEGORY_LABELS: Record<string, string> = {
  baby: "Baby",
  scarf: "Scarves & Wraps",
  shawl: "Shawls",
  doily: "Doilies & Table Mats",
  table: "Table Linen",
  potli: "Potli Bags",
  bag: "Bucket Bags",
  accessory: "Accessories",
};

export const CATEGORY_BLURBS: Record<string, string> = {
  baby: "Little dresses, rompers, and soft first layers.",
  scarf: "Shawls, ponchos, and wraps for cooler days.",
  shawl: "Larger, made-to-take-time drapes.",
  doily: "Table mats and doilies, one motif at a time.",
  table: "Runners and linens for the table.",
  potli: "Beaded drawstring pouches.",
  bag: "Everyday bucket bags.",
  accessory: "Small appliques and finishing touches.",
};

// Preferred display order; anything not listed here falls back to alphabetical, after.
const CATEGORY_ORDER = ["baby", "scarf", "shawl", "doily", "table", "potli", "bag", "accessory"];

export function getCategory(product: CollectionEntry<"products">): string {
  return product.data.heroImage.split("/")[2];
}

export function categoryLabel(slug: string): string {
  return CATEGORY_LABELS[slug] ?? slug;
}

export function sortCategories(slugs: string[]): string[] {
  return [...slugs].sort((a, b) => {
    const ai = CATEGORY_ORDER.indexOf(a);
    const bi = CATEGORY_ORDER.indexOf(b);
    if (ai === -1 && bi === -1) return a.localeCompare(b);
    if (ai === -1) return 1;
    if (bi === -1) return -1;
    return ai - bi;
  });
}
