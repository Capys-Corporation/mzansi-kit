// Run the Khronos glTF-Validator over the given files and print a small summary.
const fs = require("fs");
const path = require("path");
const validator = require("gltf-validator");

(async () => {
  const out = {};
  for (const file of process.argv.slice(2)) {
    const report = await validator.validateBytes(new Uint8Array(fs.readFileSync(file)));
    const bad = report.issues.messages.filter((m) => m.severity < 2);
    out[path.basename(file)] = {
      errors: report.issues.numErrors,
      warnings: report.issues.numWarnings,
      first: bad.slice(0, 3).map((m) => m.code + " " + (m.pointer || "")),
    };
  }
  console.log(JSON.stringify(out));
})();
