// Reuse the preview templates at build time so visitors need no JavaScript.
const fs = require("node:fs");
const html = fs.readFileSync(process.argv[2], "utf8");
global.window = {};
const slots = {};
global.document = {
  body: { dataset: { page: html.match(/data-page="([^"]+)"/)[1] } },
  querySelector(selector) {
    const key = selector.slice(1, -1);
    return html.includes(key) ? (slots[key] = {}) : null;
  },
};
require("../final-preview/content.js");
require("../final-preview/script.js");
let output = html.replace(/^ +<script src="(?:script|content)\.js" defer><\/script>\n/gm, "");
for (const [key, slot] of Object.entries(slots)) {
  const pattern = new RegExp('(<[^>]+ ' + key + '[^>]*>)</');
  if (!pattern.test(output)) throw Error("Missing template slot " + key);
  output = output.replace(pattern, (_, tag) => tag + slot.innerHTML + "</");
}
process.stdout.write(output);
