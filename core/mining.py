import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules

def get_course_rules(enrollments, courses):
    completed = enrollments[enrollments.status == "Completed"]
    if completed.empty:
        return pd.DataFrame()
    basket = pd.crosstab(completed.student_id, completed.course_id).gt(0)
    basket = basket.loc[:, basket.sum() >= 2]
    if basket.shape[1] < 2:
        return pd.DataFrame()
    itemsets = apriori(basket, min_support=0.04, use_colnames=True)
    if itemsets.empty or itemsets.itemsets.map(len).max() < 2:
        return pd.DataFrame()
    rules = association_rules(itemsets, metric="confidence", min_threshold=0.25)
    if rules.empty:
        return pd.DataFrame()
    names = dict(zip(courses.course_id, courses.course_name))
    rules["Antecedent"] = rules.antecedents.apply(lambda x: ", ".join(names.get(v, v) for v in sorted(x)))
    rules["Consequent"] = rules.consequents.apply(lambda x: ", ".join(names.get(v, v) for v in sorted(x)))
    out = rules[["Antecedent", "Consequent", "support", "confidence", "lift"]].copy()
    for col in ["support", "confidence", "lift"]:
        out[col] = out[col].round(3)
    return out.sort_values(["lift", "confidence"], ascending=False).head(30)
