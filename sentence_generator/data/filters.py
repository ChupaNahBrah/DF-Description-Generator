# Applies tag-based filtering

import logging
from collections import defaultdict

from ..data.loader import GlobalState

logger = logging.getLogger(__name__)

# Filters and adds subject IDs to a list that have the specified tag, excluding any disallowed tags
def subject_filter_by_tag(tag_filter, excluded_tags):
    logger.debug("filtering subjects by tag; filter=%r excluded_tags=%r", tag_filter, excluded_tags)

    filtered_ids = set()

    for subject_id in GlobalState.index["tags"][tag_filter]:
        # Exclude from the filter any subject that has any tags that are prohibited
        if not any(tag in GlobalState.all_subjects[subject_id]["tags"] for tag in excluded_tags):
            filtered_ids.add(subject_id)

    filtered_list = list(filtered_ids)
    logger.debug("filter returned %s options", len(filtered_list))
    return filtered_list


def filter_categories_for_tag(tag_filter=None, excluded_tags=None):
    '''
    Build a filtered category → subcategory mapping, based on included and excluded tags.
    Subcategories will be all subcategories seen in the list of subjects filtered by tags.

    Args:
        tag_filter (str or list[str]): Tag or list of tags that subjects must have
        excluded_tags (list[str]): Tags that disqualify a subject

    Returns:
        filtered_category_dict[category, set[subcategories]]: Filtered mapping of categories to subcategories
    '''
    logger.debug("filtering available categories and subcategories: tag_filter=%r excluded_tags=%r", tag_filter, excluded_tags)

    # Ensure tag_filter is a list for unified processing
    if isinstance(tag_filter, str):
        tag_filter = [tag_filter]

    filtered_subcategory_set = set()
    filtered_category_dict = defaultdict(set)

    # ─────────────────────────────────────
    # Collect all subject IDs matching any required tag
    # ─────────────────────────────────────
    tag_filter = tag_filter or [] # No required tags if falsy
    excluded_tags = excluded_tags or [] # Consider all tags if falsy
    
    # Early exit if there are no requirements for the filter -> use the default category map
    if not tag_filter and not excluded_tags:
        logger.debug("no filters; all categories are available")
        return GlobalState.index["categories"]

    if tag_filter:
        subject_ids = set()
        for tag in tag_filter:
            subject_ids.update(GlobalState.index["tags"].get(tag, []))
    else:
        # No tag filter -> start with all tags
        subject_ids = set(GlobalState.all_subjects.keys())

    # ─────────────────────────────────────
    # Filter out subjects with excluded tags, collect valid subcategories
    # ─────────────────────────────────────
    for subject_id in subject_ids:
        subject = GlobalState.all_subjects[subject_id]

        # Exclude from the filter any subject that has any tags that are prohibited
        # "If none of the tags in excluded_tags are present in this subject's tag list"
        if not any(tag in subject["tags"] for tag in excluded_tags):
            filtered_subcategory_set.add(subject["subcategory"])
        
    # ─────────────────────────────────────
    # Rebuild filtered category → subcategory mapping
    # ─────────────────────────────────────
    for category, subcategories in GlobalState.index["categories"].items():
        for sub in subcategories:
            if sub in filtered_subcategory_set:
                filtered_category_dict[category].add(sub)

    logger.debug(
        "filtered categories=%s subcategories=%s",
        len(filtered_category_dict),
        sum(len(subcategories) for subcategories in filtered_category_dict.values())
    )
    return filtered_category_dict


# Filters and adds subjects to a list that have the specified tag,
# in the specified subcategory, excluding any disallowed tags
def subject_filter_by_subcategory_tag(subcategory, tag_filter=None, excluded_tags=None):
    logger.debug(
        "filtering subjects for subcategory=%r tag_filter=%r excluded_tags=%r",
        subcategory, tag_filter, excluded_tags    
    )
    # Normalize args so the function can safely accept None, a single string, or a list.
    if tag_filter is None:
        tag_filter = []
    if isinstance(tag_filter, str):
        tag_filter = [tag_filter]
    if excluded_tags is None:
        excluded_tags = []
    if isinstance(excluded_tags, str):
        excluded_tags = [excluded_tags]
    
    
    filtered_list = []

    for candidate_id in GlobalState.index["subcategories"][subcategory]:
        candidate_dict = GlobalState.all_subjects[candidate_id]
        candidate_tags = candidate_dict["tags"]
        
        #Subject is a candidate if it has any of the required tags and none of the excluded ones
        matches_required = not tag_filter or any(tag in candidate_tags for tag in tag_filter)
        has_excluded = any(tag in candidate_tags for tag in excluded_tags)
        
        if matches_required and not has_excluded:
            filtered_list.append(candidate_id)

    logger.debug("filter returned %s subjects", len(filtered_list))
    return filtered_list