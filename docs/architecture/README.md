# Architecture entry point

Read [master design](master-design.md), [decisions](decisions.md) and [diagrams](diagrams/README.md). The portable architecture is separated from technology-dependent physical views, host integration and user bitstreams. The first implementable slice is one LUT4 tile, then routing and a generated static mesh. Keep the compiler routing model synchronized with hardware resource IDs.
