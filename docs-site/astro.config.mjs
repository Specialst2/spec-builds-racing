// Starlight over the Markdown in ../docs (copied in by scripts/sync-docs.mjs; see pages.mjs).
// `npm run build` writes ./dist. Set DOCS_SITE_URL when deploying a separate documentation site.
import starlight from "@astrojs/starlight";
import { defineConfig } from "astro/config";
import { PAGES } from "./pages.mjs";

const page = ({ slug }) => slug;
const groups = [...new Set(PAGES.flatMap((p) => (p.group ? [p.group] : [])))];

export default defineConfig({
  site: process.env.DOCS_SITE_URL,
  integrations: [
    starlight({
      title: "Spec Builds Racing docs",
      description:
        "Spec Builds Racing is based on LibreCorsa. These guides cover controls and wheels, driving, setups, and career, triple screens and VR, online racing and time trials, telemetry, downloads, modding, painting liveries, porting, translating, physics validation, and race AI.",
      logo: {
        src: "./src/assets/brand/mark.svg",
      },
      favicon: "/favicon.svg",
      head: [
        { tag: "link", attrs: { rel: "apple-touch-icon", href: "/apple-touch-icon.png" } },
        { tag: "meta", attrs: { name: "theme-color", content: "#08090d", media: "(prefers-color-scheme: dark)" } },
        { tag: "meta", attrs: { name: "theme-color", content: "#ffffff", media: "(prefers-color-scheme: light)" } },
        { tag: "meta", attrs: { property: "og:image", content: "https://corsa.uptimelabs.dev/opengraph-image.jpg" } },
        { tag: "meta", attrs: { property: "og:image:width", content: "1200" } },
        { tag: "meta", attrs: { property: "og:image:height", content: "630" } },
        { tag: "meta", attrs: { property: "og:image:alt", content: "Spec Builds Racing" } },
        { tag: "meta", attrs: { name: "twitter:image", content: "https://corsa.uptimelabs.dev/opengraph-image.jpg" } },
      ],
      social: [{ icon: "github", label: "Source on GitHub", href: "https://github.com/Specialst2/spec-builds-racing" }],
      sidebar: [
        { label: "Play Spec Builds Racing", link: "https://corsa.uptimelabs.dev/play" },
        { label: "Overview", link: "/" },
        ...PAGES.filter((p) => p.slug && !p.group).map(page),
        ...groups.map((label) => ({ label, items: PAGES.filter((p) => p.group === label).map(page) })),
      ],
      customCss: ["@fontsource-variable/geist", "@fontsource-variable/geist-mono", "./src/styles/theme.css"],
      lastUpdated: false,
      credits: false,
    }),
  ],
});
