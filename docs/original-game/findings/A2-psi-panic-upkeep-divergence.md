# A2 · Psionic attacks

BOUND: `TACP.EXE` v1.0 (ISO, non-4), listing addresses. Table `0x1C6F20`, real time `0x8879C`,
turn based `0x89B8C`, chance `0x88F50`.

Panic costs **3** energy per check. OpenApoc had it right and
[psionics.txt](../../../tools/extractors/docs/psionics.txt), which implies 2, had it wrong.

## The table

Eight bytes for each attack: cost to begin, cost per check, the unit field it changes (filled in by
`0x89298`), and by how much.

| Attack | Begin | Per check | Effect per check |
|---|---|---|---|
| 5 Probe | 8 | 3 | none |
| 6 Control | 32 | 4 | none |
| 7 Psi drain | 20 | 0 | changes energy by 0, so nothing |
| 8 Stun | 16 | 5 | 8 stun |
| 9 Panic | 10 | 3 | 8 morale |

## The rules

- **Chance.** With `a = attack × 40 / cost`, it is
  `100a(100 - defence) / (a(100 - defence) + 100 × defence)`, and at least 20 for a Probe. Defence is
  not limited, so 100 makes a unit immune to all but a Probe. The attacker must see the target
  itself.
- **Beginning.** The energy is spent whether or not the attack works, and the attacker's previous
  attack ends either way (`0x89708`).
- **Real time.** Attacks are looked at every 19 ticks (counter `0x29321C`). A new one takes effect on
  the check that begins it. When the energy runs out, the attack ends.
- **Turn based.** Trying takes 40/400 of the time units. The attack then plays out at once: it pays
  the cost per check on each step from 17 to 400 by 18, and each step has half the effect. A
  controlled unit gets the share of its time units that the attacker held out for.
- **Between rounds.** Real time checks run for 400 ticks (`0xB8D85`), so control normally ends there.
  A Probe ends with each side's turn (`0x8A334`).
- **Panic with too little morale.** If less is left than a step would take, nothing changes and the
  energy is given back.
- **Mind shield.** In a hand it makes defence `min(base + 30, 200)` once a second (`0x66669`). Put
  away, the bonus falls by one a second (`0x665A8`).
- Taking or losing control (`0x6D201`) and death (`0x60816`) end every attack by and on that unit.

## What differs in OpenApoc

An attack begins on the order and is checked 19 ticks later. The original waits for its next check,
which is up to half a second away. How aliens choose between psionic attacks (`0x93664`) is not
ported.
