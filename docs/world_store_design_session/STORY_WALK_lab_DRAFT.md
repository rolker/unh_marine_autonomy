# Walking the lab story through the design (agent's draft, 2026-12-01)

**Status: the agent's own walk, written before discussing it with Roland. Nothing here is
decided and nothing was changed in the design document because of it.**

The story, in Roland's words (2026-11-30): "Another use is a lab where we can explore how
to take other's research done here at CCOM and put it into a more "production" environemnt
in our pipelines. That means our pipelines can evolve and that we can use the existing data
to test some of those capabilites before implementing them."

## The steps

1. **A method from someone's research is chosen for a trial.** Outside the store.

2. **It is run over existing data without disturbing what is in use.**
   Has: a trial of a new method is a new definition, so a new layer beside the existing
   one; a definition can take a selection of recordings by tag, or part of a recording.
   Gap: none found.

3. **The method gets the data it works on.** Three cases, by where the method starts:
   - It starts from stored products: a new way to grid soundings, to assemble a sidescan
     mosaic from passes, or to classify the seabed from tiles.
     Has (since 2026-12-01): soundings and sidescan passes are stored, so such a trial does
     not read recordings. Gap: none found.
   - It changes how a sounding or a sample is made: a different sound-speed treatment, a
     new bottom detection.
     Gap: this plugs into the build from recordings, which is the pipeline, and the
     pipeline section is not written. Nothing says which steps of that build can be
     swapped and which stay fixed around them.
   - It needs data the store does not hold, such as water-column data.
     Has: a tool reads the recordings for what the store does not hold.
     Gap: only if the recordings do not hold it either (noted in the sound-speed research:
     whether water-column data is recorded cannot be decided after the fact).

4. **The method writes its result into the store.**
   Has: the rules for writing tiles; what every gridded type has; a band with no agreed
   rule is left empty and says so.
   **Gap, the largest in this story.** Nothing says what a method must do to be a builder:
   read through the shared reader, write through a shared writer that makes the tile's
   record, state its definition. Research code usually arrives in Python or MATLAB and
   knows nothing of this. The design says the reader does not depend on ROS (2026-12-01);
   it does not say in which languages the reader and a writer are usable.

5. **The trial's tiles say exactly which code made them.**
   Has: a tile's record names the version of the code.
   Gap: trial code is often not a released version: a branch, a notebook, uncommitted
   changes. Nothing says what the record holds then, or whether such a tile is allowed.

6. **The trial layer is compared with the one in use.**
   Has: both are layers on the same grid and frame, read side by side; products made from
   other products (a difference surface would be one).
   Gap: none found.

7. **It is judged against something trusted**, such as a reference survey.
   Has: other people's surveys are sources.
   Gap: none found at this level.

8. **The method is adopted.** The definition of the layer in use is revised to use it.
   Has: a definition is revised in place, with numbered revisions; a layer the robot
   decides from is not revised during a deployment.
   Gap: adoption on the robot (the live builder using the method) is a software release,
   outside the store. Nothing links the two, and probably nothing should.

9. **The trial layer is dropped, or kept for a paper.**
   Has: a layer can be rebuilt from its definition; an export carries its build record.
   Gap, small: nothing says how a layer is removed, or that trial layers stay off the boat
   when stores are synced.

10. **The method needs a new type of data altogether**, such as midwater targets or a
    classification.
    Has: "What every gridded type has" and the features section say what a type must
    provide; "products made from other products" is in what the store holds.
    Gap: none found.

## Seen while reading for this walk, not part of the story

"Writing tiles" has an entry from before today: "Adding to a tile without all its earlier
inputs is possible, and the tile is marked as not the same as a rebuild from scratch."
Today's entry in "How the parts fit" says a tile may be continued only if the builder saved
its whole working state with the tile. The two are about the same act and are worded
differently. To be put to Roland as its own finding.

## What the walk shows

- Trying a method that starts from stored products is well supported, and today's two
  decisions (soundings stored, sidescan passes stored) are what make it cheap.
- The largest gap is the contract for a method that writes into the store: what it must
  use and provide, and in which languages (step 4).
- A method that changes how soundings are made waits for the pipeline section (step 3).
- Smaller gaps: what a tile's record says when the code is not a released version (step
  5); removing a layer and keeping trial layers off the boat (step 9).

## Questions this leaves for Roland

1. In what form does CCOM research usually reach you: Python, MATLAB, C++, a paper only?
2. Must a trial write into the store through the shared writer, or may it write files of
   its own beside the store and be brought in only when adopted?
3. Is a tile built by unreleased code allowed in a store, if its record says so?
4. Which kind of trial do you expect first: a new way to grid or mosaic (starts from stored
   products), or a new way to make soundings (inside the build from recordings)?

## Discussed with Roland, 2026-12-01

Question 1. Roland: "Most of the time, papers and code to look at, but reimplemented to fit
my needs." The agent's reading: a method enters the store as our own code, rewritten inside
our build, so step 4's gap largely goes away. No contract for foreign research code is
needed, and question 2 (a trial writing files of its own beside the store) does not arise.
What remains of step 4 is that our own builders share one reader and one way of writing a
tile's record, which the design already asks for. Step 5 (a trial built from code that is
not a released version) remains and was put to him next.

Step 5 written into the design document on his yes: "Yes, and don't restrict what the boat
can use in the field". The agent then noticed that the morning's entry "A layer the robot
decides from is not revised during a deployment" is such a restriction, and put that to him.

Step 9's gaps written into the design document on his yes (removing a layer; which layers
are copied is chosen per machine). Step 3's second case, a method that changes how
soundings are made, still waits for the pipeline section. Questions 2 to 4 were not put to
him: 2 and 3 were answered by his reply to question 1 and the commit entry; 4 was dropped.
This walk is finished.
