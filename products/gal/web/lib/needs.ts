// The order and completeness rules for Needs you are checked in test/formal/FirstScreen.lean.

export type Source = 'configurations' | 'enforcements' | 'governance'
export type Answer = 'yes' | 'partly' | 'no' | 'not known'
// Not known: a newer report had no room in the service, so it may have changed the decision.
export type Standing = 'in force' | 'ends soon' | 'ended' | 'no owner' | 'not known'

/** One thing that a report says: an agent that asks gal or not, a rule that holds, something written that arrives, a computer's company rules, or a decision. */
export type Thing = { kind: 'guard' | 'rule' | 'item' | 'computer'; answer: Answer } | { kind: 'decision'; state: Standing }

/** A thing calls for somebody: 0 it doesn't work, 1 it partly works, 2 it will need somebody. null: it calls for nobody. */
export function rank(thing: Thing): 0 | 1 | 2 | null {
  if (thing.kind === 'decision') return thing.state === 'ended' ? 0 : thing.state === 'ends soon' || thing.state === 'no owner' ? 2 : null
  if (thing.answer === 'no') return 0
  return thing.answer === 'partly' && thing.kind !== 'guard' ? 1 : null
}

/** What doesn't work first, then what partly works, then what will need somebody. */
export const needs = <T extends Thing>(world: T[]): T[] => [0, 1, 2].flatMap((r) => world.filter((thing) => rank(thing) === r))

export const source = (thing: Thing): Source =>
  thing.kind === 'guard' || thing.kind === 'rule' ? 'enforcements' : thing.kind === 'decision' ? 'governance' : 'configurations'

export const unknown = (thing: Thing) => (thing.kind === 'decision' ? thing.state : thing.answer) === 'not known'

export type Tile = 'no answer' | 'nothing sent' | 'to do' | 'some not known' | 'fine'

/** What a page's tile says. `down` are the services that didn't answer. */
export function tile(down: Source[], world: Thing[], page: Source): Tile {
  if (down.includes(page)) return 'no answer'
  const sent = world.filter((thing) => source(thing) === page)
  if (!sent.length) return 'nothing sent'
  if (needs(sent).length) return 'to do'
  return sent.some(unknown) ? 'some not known' : 'fine'
}
