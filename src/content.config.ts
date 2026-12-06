import { pathToFileURL } from "node:url";
import path from "node:path";
import { defineCollection, z } from "astro:content";
import { glob } from "astro/loaders";

// Every page on the site is a Markdown file under content/, laid out the way
// Hugo expected, so editing works the same as before:
//   content/our-team.md                  -> /our-team
//   content/news-updates/_index.md       -> /news-updates (the section list)
//   content/news-updates/the-roots.md    -> /news-updates/the-roots
//   content/_index.md                    -> / (the homepage)
// The id is the file's path without ".md"; src/lib/site.ts turns it into a URL.
// (glob's base must be a file URL on Windows.)
const pages = defineCollection({
  loader: glob({
    pattern: "**/*.md",
    base: pathToFileURL(path.resolve("content")),
    generateId: ({ entry }) => entry.replace(/\.md$/, ""),
  }),
  schema: z
    .object({
      title: z.string(),
      description: z.string().optional(),
      // Published date (news posts and the policy archive sort by it).
      date: z.coerce.date().optional(),
      author: z.string().optional(),
      // News list: the thumbnail (under static/) and the excerpt shown with the title.
      image: z.string().optional(),
      // The list cuts the thumbnail to a report-cover shape; "whole" fits all of it inside that shape instead.
      imageFit: z.enum(["whole"]).optional(),
      summary: z.string().optional(),
      // Team bios: the line shown above the name, and the headshot (under static/).
      role: z.string().optional(),
      photo: z.string().optional(),
      // Staff bios: the address the bio's email link goes to. Bios without one show no link.
      email: z.string().email().optional(),
      // true keeps a page out of the build (for example an archived bio).
      draft: z.boolean().default(false),
      // Publish at this path instead of the one the file name gives.
      url: z.string().optional(),
      // Homepage.
      mission: z.string().optional(),
      vision: z.string().optional(),
      // Our Team page.
      layout: z.string().optional(),
      staff: z.array(z.string()).optional(),
      board: z.array(z.string()).optional(),
      // Policy & Advocacy archive.
      docdate: z.string().optional(),
      by: z.string().optional(),
      doctype: z.string().optional(),
      tags: z.array(z.string()).default([]),
      // Archive entries that live elsewhere link out instead of rendering a page.
      href: z.string().optional(),
      // Docket: on an archive entry, the matter it belongs to (a file name under
      // content/docket/, without ".md"). On a matter page, its status in a few
      // words ("Open", "Pending vote", "Won") and the next date that matters.
      matter: z.string().optional(),
      status: z.string().optional(),
      next: z.string().optional(),
      // YouTube videos shown at the top of an archive entry (id = the 11 characters
      // after "watch?v="). On the archive's _index.md, the first one is featured.
      videos: z
        .array(
          z
            .object({
              id: z.string().regex(/^[A-Za-z0-9_-]{11}$/, "a YouTube video id is the 11 characters after watch?v="),
              title: z.string(),
              caption: z.string().optional(),
            })
            .strict(),
        )
        .default([]),
    })
    .strict(),
});

export const collections = { pages };
