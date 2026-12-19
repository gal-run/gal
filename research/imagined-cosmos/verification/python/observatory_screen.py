"""Build the observatory screening from the existing, data-bound redshift inspector."""

import argparse
from pathlib import Path
from growth_instrument_film import screening_page

COMPARE = """
<details id="comparison"><summary>Compare the simulations and renders</summary>
<div class="pair-controls"><label>Comparison <select id="pair-kind"><option value="matter">Matter growth histories</option><option value="ring">Render engines</option></select></label>
<label>Wipe <input id="wipe" type="range" min="0" max="100" step="1" value="50" aria-label="Comparison boundary, percent from the left"></label><output for="wipe" id="wipe-value">50%</output></div>
<figure class="pair"><div id="pair-pictures"><img id="pair-one" src="growth-octic.webp" alt="Evolving density field"><img id="pair-two" src="growth-response.webp" alt="Constant density with altered clustering"><i aria-hidden="true"></i></div>
<figcaption><span id="pair-left">Evolving density with general relativity</span><span id="pair-right">Constant density with altered clustering</span></figcaption></figure>
<p class="notes" id="pair-description">Two first-order matter fields at redshift 0.35 share a seed, camera and exposure. Light represents simulated density. The point-like tracers are synthetic.</p>
<p class="sources"><a href="growth-fields.pvsm" download>ParaView comparison scene (.pvsm)</a> · <a href="cosmic-web-growth.vti" download>Density data for both panels (.vti)</a> · <a href="growth-comparator.blend" download>Open the instrument in Blender (.blend)</a></p>
<p class="notes"><a href="growth-fields-preview.png">View both panels as rendered in ParaView</a>. To explore them in 3D, save the scene and density data in the same folder. Open the scene with File → Load State and select that folder when prompted.</p>
</details>
"""

STYLE = """
.pair-controls{display:flex;align-items:center;gap:.7rem 1rem;flex-wrap:wrap;padding:.85rem 0}
.pair{margin:.45rem 0;max-width:1200px}.pair img{display:block;width:100%;height:100%;object-fit:cover}
#pair-pictures{position:relative;aspect-ratio:16/9;overflow:hidden;--wipe:50%;background:#090b11}
#pair-two{position:absolute;inset:0;clip-path:inset(0 0 0 var(--wipe))}
#pair-pictures i{position:absolute;left:var(--wipe);top:0;bottom:0;width:1px;background:var(--paper);pointer-events:none}
.pair figcaption{display:flex;justify-content:space-between;gap:1rem;padding:.45rem 0;color:var(--muted);font-size:.92rem}
#comparison{padding-bottom:.75rem}#comparison .notes{margin:.5rem 0}
"""

SCRIPT = """
const pairs={
  matter:['growth-octic.webp','growth-response.webp','Evolving density with general relativity','Constant density with altered clustering','Two first-order matter fields at redshift 0.35 share a seed, camera and exposure. Light represents simulated density. The point-like tracers are synthetic.'],
  ring:['observatory-ring-opengl.jpg','observatory-ring.jpg','Original OpenGL render','Blender Cycles render','The two images use the same camera position, lens angle and output dimensions. The Cycles edition adds a graduated bezel, different surface finishes and physically traced lighting.']
};
function changePair(){
  const p=pairs[$('pair-kind').value];
  $('pair-one').src=p[0];$('pair-two').src=p[1];$('pair-one').alt=p[2];$('pair-two').alt=p[3];
  $('pair-left').textContent=p[2];$('pair-right').textContent=p[3];$('pair-description').textContent=p[4];
}
$('pair-kind').addEventListener('change',changePair);
$('wipe').addEventListener('input',()=>{
  const percent=$('wipe').value+'%';
  $('pair-pictures').style.setProperty('--wipe',percent);$('wipe-value').value=percent;
});
"""


def render():
    page = screening_page()

    def replace(old, new):
        nonlocal page
        if page.count(old) != 1:
            raise ValueError(f"Unexpected screening template slot: {old[:45]}")
        page = page.replace(old, new)

    replace(
        "<title>One Ring, Two Histories · Imagined Cosmos</title>",
        "<title>One Ring, Two Histories · Observatory Cut</title>",
    )
    replace(
        "<span>Imagined Cosmos</span>", "<span>Imagined Cosmos · Observatory cut</span>"
    )
    replace(
        'src="cosmic-flight-preview.mp4"',
        'src="observatory-cut.mp4" poster="observatory-ring.jpg"',
    )
    replace('value="6.65"', 'value="7.25"')
    replace(
        '<option value="37.4">The open question</option>',
        '<option value="37.2">The simulated matter field</option><option value="48.2">The open question</option>',
    )
    replace(
        "<details><summary>Transcript, paper and sources</summary>",
        COMPARE + "<details><summary>Transcript, paper and sources</summary>",
    )
    replace("</style>", STYLE + "</style>")
    replace(
        "rail.addEventListener('input',inspectRedshift);",
        "rail.addEventListener('input',inspectRedshift);" + SCRIPT,
    )
    page = page.replace(
        '<a href="observatory.html">Watch the Observatory cut</a> · ', ""
    )
    replace(
        '<p><a href="cosmic-flight.html">Explore',
        '<p>The opening dissolves from a brass gate into a separately observed Webb photograph. The eleven-second simulated-volume scene uses CAMB’s initial matter power spectrum and 884,736 common matter tracers in a periodic 240 Mpc/h box. A first-order Zel’dovich displacement uses the density growth factor D, with a 3.5 Mpc/h Gaussian filter on the initial field. These two illustrative parameter choices use Ωm = 0.31, octic β = 0.5 and altered-response γ = 0.2329. The tabletop instead displays BAO-weighted means of normalized fσ₈. The image brightness and synthetic specks are for display.</p><p><a href="growth-instrument.html">Earlier instrument film</a> · <a href="cosmic-flight.html">Explore',
    )
    # The older screening has a link back here; keep this edition free of a self-link.
    page = page.replace(
        '<a href="observatory.html">Watch the Observatory cut</a> · ', ""
    )
    replace("</header>", '<a href="observational-atlas.html">Explore the observations in 3D</a> <a href="observed-universe-film.html">Watch the 4K Evidence Cut</a></header>')
    return page


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.parse_args().output.write_text(render())
