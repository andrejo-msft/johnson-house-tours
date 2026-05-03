// Johnson House Tours -- 11ty config.
// Mirrors the prior Python build: markdown sources in src/, single Nunjucks
// layout, inlined+minified CSS, .html permalinks (no pretty-URL rewrite).

const fs = require("node:fs");
const path = require("node:path");

const SITE_URL = "https://andrejo-msft.github.io/johnson-house-tours/";
const REPO_URL = "https://github.com/andrejo-msft/johnson-house-tours";

// Read + minify CSS once at config load. Strip comments, collapse whitespace.
function loadInlineCss() {
  const raw = fs.readFileSync(path.join(__dirname, "static", "style.css"), "utf8");
  return raw.replace(/\/\*[\s\S]*?\*\//g, "").replace(/\s+/g, " ").trim();
}

module.exports = function (eleventyConfig) {
  // Inline CSS available to layouts as {{ css | safe }}.
  eleventyConfig.addGlobalData("css", loadInlineCss());
  eleventyConfig.addGlobalData("siteUrl", SITE_URL);
  eleventyConfig.addGlobalData("repoUrl", REPO_URL);

  // Default layout + computed permalink/canonical/root for every src page.
  eleventyConfig.addGlobalData("layout", "base.njk");
  eleventyConfig.addGlobalData("eleventyComputed", {
    // src/index.md          -> /index.html
    // src/uk-2026/london.md -> /uk-2026/london.html
    permalink: (data) => {
      if (!data.page || !data.page.filePathStem) return undefined;
      return `${data.page.filePathStem}.html`;
    },
    canonical: (data) => {
      if (!data.page || !data.page.filePathStem) return SITE_URL;
      const stem = data.page.filePathStem.replace(/^\//, "");
      return `${SITE_URL}${stem}.html`;
    },
    // Relative path back to site root (matches the Python build's {root}).
    root: (data) => {
      if (!data.page || !data.page.filePathStem) return "";
      const stem = data.page.filePathStem.replace(/^\//, "");
      const depth = stem.includes("/") ? stem.split("/").length - 1 : 0;
      return depth > 0 ? "../".repeat(depth) : "";
    },
    // Source file path under src/, used to build the GitHub edit link.
    srcRel: (data) => {
      if (!data.page || !data.page.inputPath) return "";
      return data.page.inputPath.replace(/^\.?\/?src\//, "");
    },
  });

  // Filter helpers used by base.njk for breadcrumb rendering.
  eleventyConfig.addFilter("lstripSlash", (s) => (s || "").replace(/^\/+/, ""));
  eleventyConfig.addFilter("startsWith", (s, prefix) => typeof s === "string" && s.startsWith(prefix));

  // Emit .nojekyll so GitHub Pages serves all paths verbatim (incl. _-prefixed
  // ones, even though we do not currently use any).
  eleventyConfig.on("eleventy.after", () => {
    fs.writeFileSync(path.join(__dirname, "dist", ".nojekyll"), "");
  });

  // Markdown: enable raw HTML so the existing <div class="cards">, <span>
  // flags, and breadcrumb HTML in source files render unchanged.
  eleventyConfig.amendLibrary("md", (md) => {
    md.set({ html: true });
  });

  return {
    dir: {
      input: "src",
      output: "dist",
      includes: "../_includes",
      data: "../_data",
    },
    templateFormats: ["md", "njk"],
    markdownTemplateEngine: "njk",
    htmlTemplateEngine: "njk",
  };
};
