from .kb import BRANCH_IDS, CATEGORY_IDS, CATEGORIES

CLASSIFICATION_RULES = tuple(CATEGORIES)
FIT_ALT_POLICY = "policy_FIT_MUI65_FITRAH_v1"
INC_2025_POLICY = "policy_INC_BAZNAS_2025_GROSS_income_v1"


def policy_id(category, branch=None):
    if branch and (category, branch) in BRANCH_IDS:
        return BRANCH_IDS[(category, branch)]
    return CATEGORY_IDS[category]
