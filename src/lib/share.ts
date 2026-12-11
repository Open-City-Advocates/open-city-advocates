// The picture shown when a link to a page is shared (all made by
// scripts/make-share-cards.py; run it after changing a page's picture).
// A page's `shareImage` front matter comes first; then the page's own picture
// (share-images.json); then a logo card named for its part of the site.
import pagePictures from "./share-images.json";

export const pagePicture = (id: string): string | undefined => (pagePictures as Record<string, string>)[id];

export type ShareCard = "home" | "news-advocacy" | "policy-advocacy" | "our-team" | "join-us" | "post-disposition-defense";

export const shareCardImage = (card: ShareCard) => `images/share-${card}.jpg`;

// `kind` is the page kind worked out in src/pages/[...slug].astro.
export function shareCardFor(kind: string, section: string): ShareCard {
  if (kind === "news-list" || kind === "post") return "news-advocacy";
  if (kind === "policy-list" || kind === "policy-single") return "policy-advocacy";
  if (kind === "our-team" || kind === "bio") return "our-team";
  if (kind === "posting" || section === "join-us") return "join-us";
  if (kind === "report" || kind === "guide") return "post-disposition-defense";
  return "home";
}
