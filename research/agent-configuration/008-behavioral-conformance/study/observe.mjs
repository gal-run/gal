// The pinned libraries run only inside a networkless namespace.
import { createInterface } from "node:readline";
import { loadProjectContextFiles } from "/lab/node/node_modules/@earendil-works/pi-coding-agent/dist/core/resource-loader.js";
import { getEnvironmentMemoryPaths, readGeminiMdFiles, concatenateInstructions }
  from "/lab/node/node_modules/@google/gemini-cli-core/dist/src/utils/memoryDiscovery.js";
import { setGeminiMdFilename, resetGeminiMdFilename }
  from "/lab/node/node_modules/@google/gemini-cli-core/dist/src/tools/memoryTool.js";
import { PolicyEngine } from "/lab/node/node_modules/@google/gemini-cli-core/dist/src/policy/policy-engine.js";

async function evaluate({word, reverse}) {
  const names = {a:"allow", p:"ask_user", d:"deny"};
  const rules = [...(word === "off" ? "d" : word)].map((c, i) => ({
    toolName: word === "off" ? "another_report" : "gal_report",
    decision: names[c], priority: reverse ? 20-i : 10+i,
  }));
  const engine = new PolicyEngine({rules, nonInteractive:false, defaultDecision:"ask_user"});
  const r = await engine.check({name:"gal_report",args:{}}, undefined);
  return {word, decision:Object.keys(names).find(k => names[k] === r.decision) ?? "-",
    hits:Number(Boolean(r.rule))};
}

async function read({mode,cwd}) {
  if (mode === "pi") {
    const content = loadProjectContextFiles({cwd,agentDir:"/work/home"});
    return content.map(x => x.content).join("\n");
  }
  if (!["default","gemini"].includes(mode)) throw Error("unknown mode");
  resetGeminiMdFilename();
  if (mode === "gemini") setGeminiMdFilename("AGENTS.md");
  const paths = await getEnvironmentMemoryPaths([cwd]);
  const results = await readGeminiMdFiles(paths);
  return concatenateInstructions(results);
}

for await (const line of createInterface({input:process.stdin})) {
  const spec = JSON.parse(line);
  const result = spec.word ? await evaluate(spec) : await read(spec);
  process.stdout.write("OBS " + JSON.stringify(result) + "\n");
}
