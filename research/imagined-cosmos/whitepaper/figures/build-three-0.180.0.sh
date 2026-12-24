#!/usr/bin/env bash
# Rebuild just the Three.js features the offline paper simulation uses.
set -euo pipefail
figures=$(cd "$(dirname "$0")" && pwd)
stage=$(mktemp -d)
cd "$stage"
npm install --ignore-scripts --no-audit --no-fund --save-exact three@0.180.0 esbuild@0.25.10
node - <<'JS'
const lock = require('./package-lock.json').packages;
const expected = {
  three: 'sha512-o+qycAMZrh+TsE01GqWUxUIKR1AL0S8pq7zDkYOQw8GqfX8b8VoCKYUoHbhiX5j+7hr8XsuHDVU6+gkQJQKg9w==',
  esbuild: 'sha512-9RiGKvCwaqxO2owP61uQ4BgNborAQskMR6QusfWzQqv7AZOg5oGehdY2pRJMTKuwxd1IDBP4rSbI5lHzU7SMsQ=='
};
for (const [name, digest] of Object.entries(expected)) {
  if (lock['node_modules/'+name].integrity !== digest) throw Error(name+' checksum mismatch');
}
JS
cat > view-engine.mjs <<'JS'
export { Scene, PerspectiveCamera, Vector3, Color, Group, BufferGeometry, Float32BufferAttribute, LineSegments, LineBasicMaterial, Points, ShaderMaterial, WebGLRenderer, NormalBlending } from "three";
JS
./node_modules/.bin/esbuild view-engine.mjs --bundle --minify --legal-comments=none --format=iife --global-name=CosmosThree --target=es2020 --outfile=three-cosmos.min.js
echo '9f11f212e5625254564d5cbf77eb31f8e152e1b68b2e6d1692d7087d4e9871fc  three-cosmos.min.js' | sha256sum -c -
echo 'bfe119ea4fd413f5f7ca3fcd63adb0c4a073ed39daa2fe7d3e6b769e21272601  node_modules/three/LICENSE' | sha256sum -c -
python3 - <<'PYTHON'
from pathlib import Path
p=Path("three-cosmos.min.js")
p.write_bytes(b"\n".join(line.rstrip(b" \t") for line in p.read_bytes().split(b"\n")))
PYTHON
echo 'cdf2ebbe1ae5e3ebfac09c931f5dc43e64a6f863a876a0277806c133f0cbe1cb  three-cosmos.min.js' | sha256sum -c -
mkdir -p "$figures/vendor"
cp three-cosmos.min.js "$figures/vendor/"
cp node_modules/three/LICENSE "$figures/vendor/THREE-LICENSE.txt"
