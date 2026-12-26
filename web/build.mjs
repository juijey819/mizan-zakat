import { build } from "esbuild";
import { createHash } from "node:crypto";
import { mkdirSync, copyFileSync, readFileSync, writeFileSync } from "node:fs";
mkdirSync("dist/assets", { recursive: true });
await build({
  entryPoints: ["app.tsx"],
  outfile: "dist/assets/app.js",
  bundle: true,
  minify: true,
  format: "esm",
  jsx: "automatic",
});
for (const f of ["landscape.webp", "landscape.png", "style.css", "mark.svg"])
  copyFileSync(f, "dist/assets/" + f);
for (let [font, style] of [
  ["source-serif-4", "normal"],
  ["source-serif-4", "italic"],
  ["plus-jakarta-sans", "normal"],
])
  copyFileSync(
    "node_modules/@fontsource-variable/" +
      font +
      "/files/" +
      font +
      "-latin-wght-" +
      style +
      ".woff2",
    "dist/assets/" + font + "-" + style + ".woff2",
  );
const ver = (p) => createHash("sha256").update(readFileSync(p)).digest("hex").slice(0, 8);
const css = readFileSync("dist/assets/style.css", "utf8")
  .replace(
    "url(landscape.webp)",
    `url(landscape.webp?v=${ver("dist/assets/landscape.webp")})`,
  )
  .replace(
    "url(landscape.png)",
    `url(landscape.png?v=${ver("dist/assets/landscape.png")})`,
  );
writeFileSync("dist/assets/style.css", css);
const html = readFileSync("index.html", "utf8")
  .replace("/assets/landscape.webp", `/assets/landscape.webp?v=${ver("dist/assets/landscape.webp")}`)
  .replace("/assets/style.css", `/assets/style.css?v=${ver("dist/assets/style.css")}`)
  .replace("/assets/app.js", `/assets/app.js?v=${ver("dist/assets/app.js")}`);
writeFileSync("dist/index.html", html);
