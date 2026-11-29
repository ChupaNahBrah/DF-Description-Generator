# Project State

## Current Focus
The logging pass is complete based on the functions reviewed in conversation.
Finish the tag-index refactor and resume the agreed loader tests, working one
behavior at a time. Flask/UI work remains deferred.

## Current Priorities
1. Finalize and document the tag-index refactor; the user reports the full suite passed.
2. Complete the three remaining loader checks listed below.
3. Add the agreed source-data integrity tests as a separate task.
4. Expand deterministic selector, grammar, and generation coverage for known failures.

## Current Progress

### Logging
The logging pass covered loader.py (including weights), generator.py, logic.py,
selector.py, filters.py, and grammar.py. Major stages and meaningful results use
INFO; diagnostic details use DEBUG. Configuration belongs in the starting block,
not at module import time. Additional logs should address demonstrated needs.

### Tag-Index Refactor
- Target/current user implementation: tag name -> list of subject IDs.
- reset_runtime_state() initializes the tag mapping with defaultdict(list).
- load_subjects() appends each subject ID to the lists for its declared tags.
- GlobalState.all_subjects remains the authoritative source of subject metadata.
- subject_filter_by_tag() reads IDs, retrieves metadata from all_subjects,
  deduplicates eligible IDs with a set, and returns a list.
- filter_categories_for_tag() collects IDs directly from each tag list;
  it no longer calls .keys() on per-tag values.
- subject_filter_by_subcategory_tag() already returns subject IDs.
- The category filter continues returning category -> set(subcategory names).
- Test fixtures must represent per-tag values as ID lists too.
- The user reports these changes and the updated fixtures passed the full suite.

### Testing
Completed and reported passing in conversation:
- Runtime containers populate after loading and are cleared by reset.
- All four categories load: creatures, plants, items, shapes.
- Loaded subject IDs match the four expected subject JSON files.
- Subject IDs are unique across those files (a source-data integrity check).
- Every subject appears under its declared subcategory.
- One subject with zero descriptions produces a valid subject-only sentence.
- Three subjects with one XY description: the unreferenced subject receives a
  valid ID and quantity; the XY entry references two different placeholders.
- Subcategory filtering accepts any required tag, permits empty requirements,
  and lets exclusions override required matches.
- Category filtering omits subcategories with no eligible subjects.

Exactly three additions remain in the currently agreed test_loader.py scope:
1. Tag indexing: each subject appears under every declared tag.
2. Description loading: complete source records reach the correct X/XY indexes.
3. Weight loading: weights_data matches weights.json.

Some completed work is known from conversation rather than the pushed files.
GitHub main inspected for this update was e710471; its loader tests still contain
only the original population/reset checks, and its category-filter fixture still
uses per-tag metadata dictionaries. Reconcile local changes before treating that
snapshot as the complete current implementation.

## Known Issues and Verification Targets

### Subject Selection
- The earlier undefined/stale XY tag-variable issue and Y using X's requirements
  were corrected in the reviewed selector code.
- choose_subject_ids() now fills every remaining zero-valued subject slot after
  processing descriptions. This covers zero descriptions and unreferenced subjects.
- Multiple descriptions can refer to one subject placeholder. Verify that its
  final ID satisfies every applicable description slot; combining requirements
  across slots is distinct from ANY semantics within a single slot.

### Index Compatibility and Filtering
- Tags previously mapped to dictionaries of metadata keyed by subject ID;
  the current refactor replaces those values with ID lists.
- Required tags within one description slot are alternatives (ANY).
- Empty required tags mean no restriction; any excluded tag disqualifies a subject.
- Description 45 (impalement) exposed the earlier ANY/ALL mismatch: organic OR
  shape is intended. No subject needs both tags to qualify.
- Metadata lookups belong in all_subjects; keep fixtures and comments consistent.

### Resource Loading Fixes
- Uppercase .JSON extensions caused objects, plants, and shapes to be skipped.
  Their extensions were normalized to .json.
- Shape records lacked subcategory fields; these were added.
- A subsequent run loaded 1,171 subjects across four categories and 19 subcategories.
- Category presence alone does not establish complete loading; retain ID checks.

### Grammar
`grammar.py` previously treated description dicts as strings; fixed locally, needs regression test
- A previous description-dictionary/string handling bug needs a regression test.
- Verify the current implementation before treating that issue as resolved.

### Edge Cases
subject/description planning path still needs deterministic tests for edge cases
Add deterministic coverage for:
- Additional subject/description combinations beyond the two regression cases above
- X and XY description combinations
- Requested subject counts and valid subject assignments
- Empty filtering results
- Repeated generation runs

## Recent Architecture Changes
- Replaced `clear_indexes()` with `reset_runtime_state()`
- `GlobalState.index["tags"]` now uses `defaultdict(list)` with subject IDs only
- `GlobalState.index["x_descriptions"]` and `["xy_descriptions"]` now behave as direct lookup dictionaries
- `generator.py` should remain the top-level orchestration layer
- `choose_subject_ids()` should be called explicitly by `generator.py`, not hidden inside `build_grammar_plan()`

## Deferred Refactors
- Normalize tag fields when building `desc_plan` so all tag constraints are always lists
- Add a prefer-unique-descriptions toggle and finite candidate pools; allow repeats
  after unused eligible descriptions are exhausted. Keep this refactor deferred.
- Reevaluate `GlobalState.index["subcategories"]` list vs set tradeoffs later
- Remove dead helper functions in `loader.py` if confirmed unused

## Testing Priorities
The three remaining loader checks above define the current loader scope. Do not
expand it automatically. The following broader goals are a separate backlog.

1. Strengthen loader tests with invariants
   - Expected source files are loaded.
   - Subject and description IDs are valid and unique.
   - Index entries refer to the correct loaded subjects.
   - Reset followed by reload produces consistent state.
2. Add source-data integrity tests for required fields/types, description-ID
   uniqueness, usable weights, quantity bounds, and description/subject compatibility.
   Runtime validation functions are a separate implementation decision.
3. Add selector tests for tag filtering and subject count guarantees
4. Add grammar tests for 0-desc / 1-desc / XY-desc combinations
5. Add generator integration tests for stable end-to-end runs

For bug fixes, prefer a test that reproduces the failure and then verifies
the corrected behavior.

## Logging Conventions

### Logger Setup
Each module uses a module-level logger:

    import logging
    logger = logging.getLogger(__name__)

Configure logging once in the application entry point.
Do not configure handlers or call basicConfig() in individual core/data modules.

### Levels
INFO:
- Major operations beginning
- Useful completion summaries
- High-level progress that remains useful during normal troubleshooting
- Meaningful intermediate stages and generation decisions; level is not determined
  by call depth. An INFO-only run should show the sentence taking shape.
- For quick decisions, prefer one result message over start/end pairs.

Examples:
- "loading subject files"
- "loading description files"
- "loaded %s X descriptions and %s XY descriptions"
- "generation complete"

DEBUG:
- Individual files being processed
- Detailed intermediate values, counts, choices, and plans
- Options and weights behind meaningful INFO results; filter helpers use DEBUG
- Filtering inputs and candidate counts
- Internal state needed to explain a result or failure

Examples:
- "runtime data reset"
- "loading subject file %s"
- "loaded %s subject records from %s"

WARNING:
- Unexpected conditions where processing can continue and no exception
  traceback is needed
- Do not use for ordinary random outcomes or expected branches

ERROR:
- An operation failed, but there is no caught exception requiring a traceback

logger.exception():
- Use inside an exception handler when the traceback helps diagnose failure.
- Logs at ERROR level and includes the exception traceback.
- Example: "failed to read subject file %s"

Logging a failure does not determine whether execution should continue.
Choose whether to continue or raise based on the function's requirements.

### Message Style
- Start messages with lowercase.
- Use concise, direct wording.
- Omit ending periods.
- Use "loading..." for operations beginning and "loaded..." for completed work.
- Describe failures as "failed to..." followed by the operation.
- Include relevant filenames, IDs, tags, counts, or choices.
- Prefer counts and identifiers over dumping entire datasets.
- Do not manually prefix messages with module names or log levels.
- Avoid messages that merely narrate each line of code.
- Emit success messages only after the relevant operation succeeds.

### Formatting Values
Use logging placeholders with values passed as separate arguments:

    logger.debug("loaded %s subjects", subject_count)

Do not use f-strings or preformatted strings in logging calls.
Use f-strings for ordinary string construction outside logging, including exception messages.

Use %s for ordinary values, including numbers and collections.
Use %r when the exact representation helps reveal an ambiguous value, especially
string identifiers or arguments accepting strings, lists, or None. Lists and
dictionaries already display their elements using representations with %s.
In f-strings, {value!r} provides the corresponding conversion.

Passing arguments separately defers message formatting.
It does not defer function calls used to calculate those arguments.

### Logging Ownership
- generator.py logs major pipeline boundaries and useful overall results.
- Individual modules log meaningful results and details of their own operations.
- General helpers such as weighted_choice() keep diagnostic details at DEBUG.
- Do not add a log at every level merely to fill a pattern.
- Avoid duplicate messages at multiple layers unless they add context.
- Keep core generation reusable: use logging for diagnostics instead of print().
- CLI output intended for the user remains separate from diagnostic logging.

### Failure Ownership
- Required-data loaders log caught JSON/filesystem failures and raise again.
- load_data() coordinates; the starting block catches those failures and exits 1.
- Do not log the same traceback at multiple levels.
- Use logger.exception() only inside an exception handler.
- Explicit invalid-value checks raise descriptive specific exceptions; bare raise
  re-raises an exception currently being handled.
- Unexpected generation bugs remain visible during development; do not broadly
  catch KeyError, TypeError, or ValueError just to suppress them.

## Current Rule of Thumb
Use focused tests to protect important rules and previous bugs. Finish agreed
module scope before moving on; add broader work only through an explicit scope
decision. Prefer bounded fixes/refactors over a rewrite of the generation pipeline.

## Working Approach
- Follow execution order when reviewing logging.
- Make small, focused changes.
- Verify each change before expanding scope.
- Update this document when a task is completed or priorities change.

## Architecture Decisions
- Keep file loading centralized in loader.py.
- Keep generator.py as the top-level orchestrator.
- Call choose_subject_ids() explicitly from generator.py.
- Keep CLI/UI behavior separate from generation logic.
- reset_runtime_state() replaces clear_indexes().
- The tag index maps tags to lists of subject IDs; metadata lives in all_subjects.
- select_descriptions() was renamed build_description_plan().
- select_subjects_for_descriptions() was renamed build_grammar_plan().
- enforce_constraints() was renamed assign_subjects_to_descriptions().
- X and XY description indexes provide direct lookup by description ID.
- Flask/UI expansion remains deferred while the backend is stabilized.