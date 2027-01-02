# 0008 · Share item instructions at build time

**Experimental for 0.3**

The Station's claim ticket and Moonpost's two letters all need a pickup
and immediate feedback. The wording belongs to the item. Moonpost also
needs two deliveries with different responses. A handler still decides
who accepts each letter and what happens when both arrive.

Use [named item definitions](../language/SPIEL.md#reusable-item-actions)
written in SPIEL. Each call names one item. The compiler binds `it`
and looks up text properties in specific operand positions. This keeps
quoted words literal and gives authors an error for an unknown property.
The existing action compiler checks the expanded steps in the caller's
context. Source traces preserve the definition and call site.

The trade-off is repeated instructions at each call. This saves a runtime
call stack and dictionary. The Station compiles to the same bytes as its
handwritten pickup. The [tests](../../tests/test_vocabulary.py) compare
the story tables too. Moonpost measured 3,637 tokens and 5,522 compressed
bytes in native PICO-8, or 3,325 tokens and 5,691 bytes with compact data.

`import inventory` selects a [bundled file](../../src/spiel/examples/library/inventory.spiel).
A copy of a demo keeps working outside the checkout with the same package
installed. A game can add definitions through its existing ordered source
list. There is no directory search or import precedence. Duplicate definitions
fail the build. This trial leaves nested calls, mutable properties, namespaces
and importing third-party packages open for later games.

Moonpost's story, rooftop backdrop and sprite sheet were drawn and written
for this experiment. Both delivery orders have [recorded routes](../../src/spiel/examples/moonpost/moonpost.lives.spiel).
