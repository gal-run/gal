/* eslint-disable @typescript-eslint/no-require-imports -- Node's built-in test runner loads this CommonJS suite, like the other tests/*.cjs. */
const assert = require("node:assert/strict");
const { createHash } = require("node:crypto");
const { existsSync, readFileSync } = require("node:fs");
const { resolve } = require("node:path");
const test = require("node:test");

const root = resolve(__dirname, "..");
const read = path => readFileSync(resolve(root, path));
const digest = bytes => createHash("sha256").update(bytes).digest("hex");
// The interactive pages in public/ are not published with this repository (see README); their tests run where they are.
const page = path => (existsSync(resolve(root, path)) ? {} : { skip: `${path} is not in this checkout` });

test("the 3D demo tracks Figure 1 and its editable scene", page("public/condensate-expansion-3d.html"), () => {
  const html = read("public/condensate-expansion-3d.html").toString();
  const data = html.match(/id="cosmos-condensate-trajectories">([^<]+)<\/script>/);
  assert.ok(data, "Missing paper trajectories");
  const model = JSON.parse(data[1]);
  assert.equal(model.figure_sha256, digest(read("whitepaper/figures/neutral_sextic_matching.py")));
  assert.equal(model.template_sha256, digest(read("whitepaper/figures/condensate-expansion-3d.template.html")));
  const engine = read("whitepaper/figures/vendor/three-cosmos.min.js");
  assert.equal(model.engine_sha256, digest(engine));
  assert.ok(html.includes(engine.toString()));
  assert.deepEqual(model.branches.map(branch => branch.curvature), [0.2,0.4]);
  for (const branch of model.branches) {
    assert.equal(branch.scale.length, 201);
    assert.equal(branch.rate.length, branch.scale.length);
    assert.equal(branch.scale[0], 1);
    assert.equal(branch.rate[0], 1);
    for (let i=1; i<branch.scale.length; i++) {
      assert.ok(branch.scale[i] > branch.scale[i-1]);
      const volume = branch.scale[i] ** 3;
      const c = branch.curvature;
      const expected = c + 0.60/volume**2 + (1-c-0.60+0.05)/volume**3 - 0.05/volume**4;
      assert.ok(Math.abs(expected-branch.rate[i]**2) < 4e-9, "Stale Figure 1 dynamics");
    }
  }
  assert.deepEqual(model.branches.map(branch=>branch.scale.at(-1).toFixed(3)), ["2.839","3.861"]);
});

test("the film presents the released distance covariance and the computed growth forecast", page("public/cosmic-flight.html"), () => {
  const html = read("public/cosmic-flight.html").toString();
  const json = id => JSON.parse(html.match(new RegExp('id="' + id + '" type="application/json">([^<]+)</script>'))[1]);
  const survey = json("survey-data");
  const archive = JSON.parse(read("data/dr2-exact/bao.json"));
  assert.deepEqual(survey.observations.map(p => p.value), archive.value);
  assert.deepEqual(survey.covariance, archive.cov);
  const companions = json("survey-companions");
  assert.deepEqual(companions.forecast, JSON.parse(read("verification/results/survey-growth-forecast.json")));
  assert.deepEqual(companions.response, JSON.parse(read("verification/results/growth-response.json")));
  assert.equal(companions.growth.length, 4);
  assert.equal(companions.cmb.length, 3);
  assert.equal(companions.sn.length, 4);
  assert.ok(html.includes(read("whitepaper/figures/survey-atlas.js").toString()));
  assert.ok(html.includes(read("whitepaper/figures/m74-webb.webp").toString("base64")));
  assert.ok(html.includes("I want to solve dark energy from a software perspective"));
});
