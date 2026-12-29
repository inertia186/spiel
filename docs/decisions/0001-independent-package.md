# 0001 · Extract SPIEL from Cartport

**Accepted for 0.1.0** · [Design decisions 345–364](../design/22-establishing-spiel-as-an-independent-project.md)

The original compilers knew the Cartport checkout layout. Reusing them
elsewhere required copying code and artwork together. Publish one installable
Python package containing the compiler, PICO-8 Lua runtime, examples and
test driver. Keep resources under `src/spiel` so editable installs and wheels
resolve the same files without external data directories.

Cartport owns game-specific packers, integration tests, published web
exports and a snapshot of the three story files it displays. Pin the
framework revision and compare those files with the installed package
when updating. This keeps a static website build independent of Python
and PICO-8.

The first three commits preserve the framework paths of the original
Cartport changes and reference their source commits. The regression suite
pins both compiled demos by digest. A grammar rewrite or new bytecode
format would complicate verification and can be evaluated separately.
