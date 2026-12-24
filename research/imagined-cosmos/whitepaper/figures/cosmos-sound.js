/* Original stereo sonification for the two Figure 1 expansion histories. */
function createExpansionScore(history, onAvailability = () => {}, measuredTones = () => null) {
  let context, bus, voices, bed;
  let enabled = false, volume = 0.42, revision = 0;
  const gainAt = (parameter, value, time) => parameter.setTargetAtTime(value, time, 0.018);

  function build() {
    const Audio = window.AudioContext || window.webkitAudioContext;
    if (!Audio) throw new Error("This browser has no Web Audio output.");
    context = new Audio();
    bus = context.createGain();
    bus.gain.value = 0;
    bus.connect(context.destination);
    bed = [55,82.4069,123.4708].map((hz,i) => {
      const osc=context.createOscillator(), mix=context.createGain(), pan=context.createStereoPanner();
      osc.type=i===1?"triangle":"sine"; osc.frequency.value=hz; mix.gain.value=0;
      pan.pan.value=[-.42,.35,.12][i]; osc.connect(mix).connect(pan).connect(bus); osc.start();
      return {osc,mix,hz};
    });
    voices = history.branches.map((_, index) => {
      const pan = context.createStereoPanner();
      pan.pan.value = index === 0 ? -0.76 : 0.76;
      pan.connect(bus);
      return [[1,0.19], [1.5,0.048], [2,0.024], [3,0.012]].map(([multiple, level]) => {
        const osc = context.createOscillator();
        const mix = context.createGain();
        mix.gain.value = level;
        osc.type = "sine";
        osc.connect(mix).connect(pan);
        osc.start();
        return {osc, multiple};
      });
    });
  }

  function tune(frame) {
    if (!context || !voices) return;
    const observed = measuredTones(frame);
    // Sparse original accompaniment. Its pitches serve the score, not an observable.
    const bloom=observed ? Math.sin(Math.PI*Math.min(1,(frame-200)/200))**2 : 0;
    bed.forEach(({osc,mix,hz},i)=>{
      gainAt(osc.frequency,hz*(frame>340?1.122462:1),context.currentTime);
      gainAt(mix.gain,bloom*(i===0?.048:.020),context.currentTime);
    });
    history.branches.forEach((branch, index) => {
      const fundamental = observed ? observed[index] : 110 * branch.scale[frame];
      for (const {osc, multiple} of voices[index]) {
        gainAt(osc.frequency, fundamental * multiple, context.currentTime);
      }
    });
  }
  function update(frame, playing) {
    tune(frame);
    if (bus) {
      const t = context.currentTime;
      bus.gain.cancelScheduledValues(t);
      gainAt(bus.gain, enabled && playing ? volume : 0, t);
    }
  }
  function audition(frame) {
    if (!enabled || context?.state !== "running") return;
    update(frame, true);
    gainAt(bus.gain, 0, context.currentTime + 0.26);
  }
  async function toggle(frame, isPlaying) {
    const request = ++revision;
    enabled = !enabled;
    if (!enabled) { update(frame(), false); return false; }
    try {
      if (!context) build();
      if (context.state !== "running") await context.resume();
      if (request !== revision) return enabled;
      if (isPlaying()) update(frame(), true); else audition(frame());
    } catch {
      if (request === revision) {
        enabled = false;
        if (bus) update(frame(), false);
        onAvailability("Audio is unavailable in this browser.");
      }
    }
    return enabled;
  }
  return { toggle, update, audition,
    setVolume(value) { volume = Math.max(0, Math.min(1, Number(value))); },
    get enabled() { return enabled; },
    mute() { enabled = false; revision++; if (bus) update(0,false); }
  };
}
