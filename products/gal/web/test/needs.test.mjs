// The rule of the first screen, with the cases of its Lean specification (study 036, formal/FirstScreen.lean).
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { needs, rank, source, tile } from '../lib/needs.ts'

const answered = (kind, answer) => ({ kind, answer })
const decided = (state) => ({ kind: 'decision', state })
const ALL = [
  ...['guard', 'rule', 'item', 'computer'].flatMap((kind) => ['yes', 'partly', 'no', 'not known'].map((answer) => answered(kind, answer))),
  ...['in force', 'ends soon', 'ended', 'no owner', 'not known'].map(decided),
]

// One line for each way of calling in `Calls`, with its rank.
const CALLS = [
  [answered('guard', 'no'), 0], [answered('rule', 'no'), 0], [answered('rule', 'partly'), 1], [answered('item', 'no'), 0], [answered('item', 'partly'), 1],
  [answered('computer', 'no'), 0], [answered('computer', 'partly'), 1], [decided('ended'), 0], [decided('ends soon'), 2], [decided('no owner'), 2],
]
const calling = (thing) => CALLS.find(([one]) => JSON.stringify(one) === JSON.stringify(thing))

test('needs_iff: the list holds exactly the things that call for somebody', () => {
  for (const thing of ALL) {
    assert.equal(needs([thing]).length, calling(thing) ? 1 : 0, JSON.stringify(thing))
    assert.equal(rank(thing), calling(thing)?.[1] ?? null, JSON.stringify(thing))
  }
})

test('needs_sorted: no item stands above one that is worse, and equal ones keep their order', () => {
  const world = [...ALL, ...ALL].reverse().map((thing, n) => ({ ...thing, n }))
  const listed = needs(world)
  assert.equal(listed.length, 2 * CALLS.length)
  for (let i = 1; i < listed.length; i++) {
    const [above, below] = [listed[i - 1], listed[i]]
    assert.ok(rank(above) < rank(below) || (rank(above) === rank(below) && above.n < below.n), `${JSON.stringify(above)} above ${JSON.stringify(below)}`)
  }
})

test('each branch of a tile', () => {
  assert.equal(tile(['enforcements'], [answered('rule', 'no')], 'enforcements'), 'no answer')
  assert.equal(tile([], [answered('rule', 'no')], 'governance'), 'nothing sent')
  assert.equal(tile([], [answered('rule', 'no'), answered('rule', 'not known')], 'enforcements'), 'to do')
  assert.equal(tile([], [answered('rule', 'yes'), answered('guard', 'not known')], 'enforcements'), 'some not known')
  assert.equal(tile([], [answered('rule', 'yes'), decided('ends soon')], 'enforcements'), 'fine')
  assert.equal(tile([], [decided('in force'), decided('not known')], 'governance'), 'some not known')
})

test('fine_iff: a page says that all is well exactly when it is', () => {
  const worlds = [[], ...ALL.map((one) => [one]), ...ALL.flatMap((one) => ALL.map((two) => [one, two]))]
  for (const down of [[], ['configurations'], ['enforcements'], ['governance']]) {
    for (const world of worlds) {
      for (const page of ['configurations', 'enforcements', 'governance']) {
        const sent = world.filter((thing) => source(thing) === page)
        const well = !down.includes(page) && sent.length > 0 && sent.every((thing) => !calling(thing) && (thing.answer ?? thing.state) !== 'not known')
        assert.equal(tile(down, world, page) === 'fine', well, JSON.stringify({ down, world, page }))
      }
    }
  }
})
