# Roadmap

An **envisioned** feature is a design goal. **Planned** means selected for a
milestone. **Experimental** features can change as we gather evidence.
**Supported** features have documentation, examples and regression tests.

| Milestone | Outcome |
| --- | --- |
| 0.1.0 | Independent Python package, table packing, two unchanged Spieler demos, a beginner adventure, Monkey Lives and Cartport integration |
| 0.2 | Explore movement, proximity and richer interaction through the ride adventure |
| 0.3 | Try reusable vocabulary, properties and libraries in a second game |
| 0.4 | Generate and validate assets or puzzles at build time |
| 0.5 | Extend Monkey Lives and introduce Backstage inspection tools |
| 1.0 | A stable set of capabilities an independent author can use to ship a game |

The 0.2 experiment now includes a playable boat trip, a bridge performance
and a way to get the dragon aboard. The long playthrough also motivated an
early [recording inspector](docs/testing/inspect.md) from the Backstage
plans. It can show source lines, branch outcomes and captured frames.
The first 0.3 experiment shares [inventory actions](docs/decisions/0008-item-vocabulary.md)
between The Station and [Moonpost](src/spiel/examples/moonpost). These
experiments are in the development checkout. Later milestones are provisional.

The draft language and Python interfaces may change during 0.x. Additional
platforms, simulation, multiplayer, a graphical Backstage and optional AI
assistance are [envisioned](docs/design/README.md).

We will test the adventure engine through the story of getting a dragon
onto a ride. In parallel, existing games can try smaller parts of SPIEL.
A useful milestone should leave someone with a playable example, a better
tool or a measured improvement.
