// The Policy & Advocacy library's filters.

// Tags that say what kind of hearing an entry came from rather than what it is
// about; the library's Topic filter and the News & Advocacy page leave them out.
export const LIBRARY_TOPIC_EXCLUDE = new Set(["Legislation", "Oversight"]);

// The library's Type filter groups the archive's doctypes.
export const TYPE_GROUPS = ["Testimony", "Letters & comments", "Research & stories"] as const;
export function typeGroup(doctype: string | undefined): string {
  if (!doctype) return "";
  if (doctype === "Testimony") return "Testimony";
  if (doctype === "Research" || doctype === "Advocacy story") return "Research & stories";
  return "Letters & comments";
}
