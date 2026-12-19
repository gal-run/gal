export type ResumableLoopPhase = "idle" | "running" | "paused" | "done";

export type ResumableLoopState = {
  phase: ResumableLoopPhase;
  index: number;
};

export type ResumableLoopAction = "start" | "pause" | "complete" | "reset";

export type ResumableLoopControls = {
  start: () => void;
  pause: () => void;
};

// Pure transition used by the CVC-2 teaching loop. In particular, pausing and
// resuming preserve the current trace index instead of leaving the UI stuck in
// a nominally-running state after its timer has stopped.
export function transitionResumableLoop(
  state: ResumableLoopState,
  action: ResumableLoopAction,
): ResumableLoopState {
  switch (action) {
    case "start":
      return state.phase === "done" ? state : { ...state, phase: "running" };
    case "pause":
      return state.phase === "running" ? { ...state, phase: "paused" } : state;
    case "complete":
      return { ...state, phase: "done" };
    case "reset":
      return { phase: "idle", index: 0 };
  }
}

// Advance exactly one trace step while running. Paused/idle/done loops are
// inert, so a stopped timer cannot move the visible index. Reaching the final
// trace entry marks the loop complete without stepping beyond the array.
export function advanceResumableLoop(
  state: ResumableLoopState,
  traceLength: number,
): ResumableLoopState {
  if (state.phase !== "running") return state;

  const lastIndex = Math.max(traceLength - 1, 0);
  if (state.index >= lastIndex) {
    return { phase: "done", index: lastIndex };
  }

  return { phase: "running", index: state.index + 1 };
}

// Executable control wiring shared by the rendered CVC-2 button and tests.
// Idle/paused both invoke the same start callback; running invokes pause; a
// completed loop is inert until the parent reset control resets the solver.
export function invokeResumableLoopControl(
  phase: ResumableLoopPhase,
  controls: ResumableLoopControls,
): "start" | "pause" | null {
  if (phase === "idle" || phase === "paused") {
    controls.start();
    return "start";
  }
  if (phase === "running") {
    controls.pause();
    return "pause";
  }
  return null;
}
