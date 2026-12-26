// Written by gal apply. OpenCode asks gal here before and after each action, so that it follows .agents/rules.gal.
import { spawn } from "node:child_process"

const ask = (cwd, call) =>
  new Promise((answer, refuse) => {
    const gal = spawn("gal", ["follow", "opencode"], { cwd })
    let said = "", why = ""
    gal.stdout.on("data", (text) => (said += text))
    gal.stderr.on("data", (text) => (why += text))
    gal.stdin.on("error", () => {})
    gal.on("error", () => refuse(new Error("This project needs gal, and it can't be started here. So this is refused.")))
    gal.on("close", (code) => {
      try {
        if (code === 0) return answer(JSON.parse(said))
      } catch {}
      refuse(new Error(why.trim() || "gal gave no answer, so this is refused."))
    })
    gal.stdin.end(JSON.stringify(call))
  })

export const Gal = async ({ client, directory }) => {
  const parents = new Map(), texts = new Map(), notes = new Map()
  // A helper has a session of its own. What it does belongs to the one that started it.
  const first = async (id) => {
    if (!parents.has(id)) parents.set(id, (await client.session.get({ path: { id }, throwOnError: true })).data.parentID)
    return parents.get(id) ? first(parents.get(id)) : id
  }
  const tell = async (moment, id, more) => {
    const session = await first(id)
    return ask(directory, { hook_event_name: moment, cwd: directory, session_id: session, ...(session === id ? {} : { agent_id: id }), ...more })
  }
  return {
    "tool.execute.before": async ({ tool, sessionID, callID }, action) => {
      const { refuse, input, text } = await tell("PreToolUse", sessionID, { tool_name: tool, tool_input: action.args })
      if (refuse) throw new Error(refuse)
      if (input) Object.assign(action.args, input)
      // The model reads nothing before the result.
      if (text) notes.set(callID, text)
    },
    "tool.execute.after": async ({ tool, sessionID, callID, args }, result) => {
      const { text } = await tell("PostToolUse", sessionID, { tool_name: tool, tool_input: args, tool_response: result.output })
      for (const said of [notes.get(callID), text]) if (said) result.output += `\n\n${said}`
      notes.delete(callID)
    },
    "experimental.chat.system.transform": async ({ sessionID }, prompt) => {
      if (!sessionID) return
      if (!texts.has(sessionID)) texts.set(sessionID, (await tell("SessionStart", sessionID)).text)
      if (texts.get(sessionID)) prompt.system.push(texts.get(sessionID))
    },
  }
}
