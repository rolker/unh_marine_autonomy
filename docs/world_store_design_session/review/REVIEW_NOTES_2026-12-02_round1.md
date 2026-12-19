# Review notes: world_store_design.md

Written 2026-12-02T12:17:13-05:00

**Decision**: none (notes only)

## Note 1 (lines 5-6)

> Midwater targets from
> water-column data, 

Why? I don't remeber saying this. I don't see a reason we should not support this, but we don't need to design it now.

## Note 2 (lines 6-7)

> but the design should not
> preclude them.

now I understand the begining of this sentence. Maybe word this in a way that doesn't give the impression that we are excluding things.

## Note 3 (lines 12-14)

> The store gives a robot
>    up-to-date navigation data, and supports on-board quality assessment and automated
>    coverage planning. This is the primary goal.

This seems to be missing the component about using the data for updating costmaps used for navigation in real time. 

## Note 4 (lines 46-46)

> single file

or collection of files if that's more practical. The xtf exporter for example can split files so they don't get too big.

## Note 5 (lines 46-46)

> A store product can also be exported

One thing that I would like to check is that the exported products representing the raw data, such as XTF or GSF files can be done so from the bags only without needing stores processing

## Note 6 (lines 82-83)

> methods from research at CCOM
> are tried on existing data before they are adopted

In the past 25+ years, a lot of research has been done at CCOM and some of it is out there in products. My vision is to incorporate those  that make sense for use with marine robotics in a framework where they can all be used together and serve as a showcase for the lab's work and a reference implementation maybe.

## Note 7 (lines 91-92)

> The store includes the data needed to support collecting and processing data
>   for the stores, such as charts, datum grids and earlier surveys.

Sound speed is a big topic that probably deserves mention here.

## Note 8 (lines 160-161)

> The store's location is a setting, never fixed in code, so a test or a simulator uses its
> own.

This might not belong at this level, but a default location we use is ~/data/world

## Note 9 (lines 239-239)

> A source is identified by its content

So, as more data is collected, it won't be able to always all be at the same place. In the office, some of it might get moved to a share drive. On the boat, it might be moved off an no longer be accessible from the boat. A couple of remarks about that is that products that are generated on the boat, or copied there, may no longer be rebuildable there. So missing sources should be OK and handled gracefully. Similarly, some outside public sources might need to be copied locally such as datum frids and ENCs to be used. Supporting the automatic retrevel of such is already implemented (or prtly so).
