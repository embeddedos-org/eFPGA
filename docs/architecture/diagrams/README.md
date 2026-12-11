# Architecture designs (conceptual)

Each vector SVG has editable Graphviz DOT source next to it. These are logical architecture drawings, not PCB schematics, physical silicon layouts or measured designs.

| Design | Drawing | Editable source |
|---|---|---|
| Independent ecosystem | [SVG](ecosystem.svg) | [DOT](ecosystem.dot) |
| Universal fabric | [SVG](fabric.svg) | [DOT](fabric.dot) |
| Manufacturing and programming pipelines | [SVG](pipelines.svg) | [DOT](pipelines.dot) |
| Product family and generations | [SVG](profiles.svg) | [DOT](profiles.dot) |
| Proposed configuration state machine | [SVG](configuration.svg) | [DOT](configuration.dot) |

Render with `dot -Tsvg ecosystem.dot -o ecosystem.svg` from this folder. Open SVGs directly in a browser or vector editor. The diagrams describe target architecture; only the LUT demo and host tools have starter code.
