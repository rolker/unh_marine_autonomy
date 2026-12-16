# Review notes: top_page.md

Written 2026-12-16T13:59:02-05:00

**Decision**: none (notes only)

## Note 1 (lines 16-32)

> *(kept 2026-12-16)*
>
> ```
>  SOURCES                         RECORDS ABOUT SOURCES
>  recordings, charts, datum       corrections, exclusions,
>  grids, casts, as received       tags, footprints
>            \                       /
>             v                     v
>        BUILD, following a layer's DEFINITION
>                      |
>                      v
>        LAYER: tiles, soundings, features or profiles,
>               each with its own record  ----> can be a source
>                      |                        for another layer
>                      v
>        READER  -->  CLIENTS
> ```

Either we create a cleaner diagram or drop this
