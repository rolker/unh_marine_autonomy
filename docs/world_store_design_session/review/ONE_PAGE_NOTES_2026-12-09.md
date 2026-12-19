# Review notes: ONE_PAGE_DRAFT_2026-12-09.md

Written 2026-12-09T10:47:53-05:00

**Decision**: changes requested

## Note on the whole draft

What about a one liner like: Provide a common data backbone supporting seafloor mapping with marine robotics.

I'm a bit iffy on the seafloor mapping part since I don't want to exclude using camera data for storing other collision avoidance data as an example. I guess that's a nuance that can be addressed later and the one liner I'm proposing doesn't necessarily exclude this if all relevant collision avoidance data supports marine robotics safe navigation.

## Note 1 (lines 7-8)

> **Aim.** Bring the CCOM research that suits marine robots into one framework where the
> methods work together, on the robots and for the people who run them.

I think this is one purpose of project11 in general. For the stores, it is more of the data backbone to facilitate marine robotics operations that may include the incorporation of CCOM research. 

## Note 2 (lines 12-15)

> 1. **Live decisions on the robot** (primary): up-to-date navigation data, including the
>    costmaps' depths, for quality assessment and coverage planning on board.
> 2. **Useful data for the operator**, live and between deployments, fast enough to plan the
>    next one.

Goals 1 and 2 belong to a common theme of live data during data collection. I think live data usage can be its own theme with its own principles. Efficient use of bandwidth, tradeoffs with being exact and providing a useful product to the planner in a given timeframe, keeping the operator informed with relevant data for the mission. Once the mission is done, and we turn to post processing and analysis, those are a different theme. One connection is the store providing support for the live ops in the form of static data for the navigation and datum stuff. The live layer does seem like the odd man in the stores design and the reason to consider it is for the uniformity in data processing and other similar mechanisms. 

## Note 3 (lines 16-19)

> 3. **All the data together**: every type, every place, one store for methods that use
>    several passes and types.
> 4. **Data kept intact and usable beyond the store**: raw recordings kept and never
>    rewritten, products exportable.

These touch on the theme of what to do once the data is collected. Making it useable to others in its raw form so data could be collected once on the boat, not twice, and exported into a form that a traditional hydrographic pipeline can ingest. Processing the data automatically to produce good representatice products without manual labor so the data can quickly be explored shortly after a mission such that all the data can be seen together. Produce reference data to go back on the boat (or produce it on the boat) to be ready for the next deployment so the boat can use the processed data to plan remain covereage and for safety of navigation.

## Note 4 (lines 21-21)

> **Not goals:** replacing the traditional hydrographic chain; data cleaning as a workflow.

Altho this is not a goal, we are straying in that direction with applying techniques to automatically process the data to give us a hint as what a final product would look like, and that is to assess if we are indeed collecting the data at a quality needed for hydrographic processing, or for whatever the end purpose is. If the hydrographic comunity was to adopt what we produce as an automated pipeline, I would not be opposed. I'm not sure if it means we need to change this line at all, or consider omiting it. We should use the existing parts of traditional hydro processing that make sense, not re-invent them unless it's to make it more suitable for our needs.

## Note 5 (lines 26-26)

> ## What every part can rely on

This list of 14 items seems a bit of a grab bag rather than a coherent design. maybe it just needs to be organized in groups of higer level themes or something?

## Note 6 (lines 28-34)

> 1. **Sources are never changed, are known by their content, and are not held by the
>    store.**
> 2. **Everything done to a source is a record about it** (a correction, an exclusion, a tag
>    or a footprint), applied at build and moved with the store.
> 3. **Every product can be built again from its sources and their records.**
> 4. **Every product records what it was built from**, and out of date is decided from that
>    record.

These are related to the source data. For us, that is ROS bags for the collected data and native formats for supporting data such as ENCs and datum grids. It would be nice to design this to be agnostic to the dource data format, but not at the expense of complicating ROS bag support. 

## Note 7 (lines 35-37)

> 5. **One frame for the whole store**; every source is converted on the way in.
> 6. **One global tile grid, with coarser levels for every gridded type**, so a view zoomed
>    out never goes blank.

These serve goal 3, which makes all the data work well together by using a tileing strategy for raster data, a common reference frame, etc. We mention tiles for raster data, but vector data is not mentioned. Also the use of tiles is up at this level of design because we settled on it before we fully designed this I guess? 

## Note 8 (lines 49-49)

> 14. **A new site changes no settings**: what is known about a place is data in the store.

A lot of the wording seems to use clever sounding AI style like this rather than a plainer point that better expresses my intent. This one might be something like. "The ROS bags should include all the data needed to process the data. That means datum information, sonar settings, or any relevant metadata. In post processing, a user should not need to specify any additional information in order to produce stores products." It can be worded differently that this, but not at the expense of understanding what this means. Many of the other items suffer from this. I know I approved a lot of the wording, which is part of the problem I'm identifying with this process, I'm presented with too many decisions lacking a clear organized structure.
