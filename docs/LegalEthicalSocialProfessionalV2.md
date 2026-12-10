# Legal, Ethical, Social and Professional Considerations

**Sprint 3 – Use Case 1: Producer Product Listing and Inventory Management**

Use Case 1 covers two main workflows in the Bristol Regional Food Network. Producers first submit new products for validation and publication. Later they can edit those published products — updating stock, seasonal availability, and any other product details.

---

## Legal Concerns

Food businesses that sell online must make mandatory allergen information available to the customer before purchase and again at the point of delivery. For example, a prepacked loaf made with wheat flour and sesame seeds must clearly emphasise both wheat and sesame in the ingredients list (Food Standards Agency, 2026, paras 58, 72 and 86).

In our Camunda forms the allergen field is currently optional. A baker may still be finalising a recipe, so the workflow should let them save a draft and use the correction path to complete the allergen declaration before the product is published. A gateway can enforce that the field is filled in before publication is allowed.

A producer’s account email or an uploaded organic certificate can contain personal data. The marketplace operator must have a lawful basis for processing that data and should only collect and keep what is actually needed (Information Commissioner’s Office, 2026). On the public listing it is enough to show the farm’s trading name and a general locality.

---

## Ethical Concerns

When a producer ticks the organic box, the form asks for a certificate ID. Food that is marketed as organic must have the appropriate certification (Department for Environment, Food & Rural Affairs, 2025). Publishing an unverified organic claim could mislead customers and put genuine certified producers at a disadvantage.

If the verification service times out, the claim should stay in a “pending” state and the producer should be told why. The operator also needs a practical way to review the evidence promptly — especially for produce that only has a short selling season.

The catalogue should clearly distinguish “sold out” from “out of season”. Seasonal dates should be checked whenever a customer views a product. That way a product that still has stock can automatically show as out of season once its availability window ends, even if the producer has not made any manual edit. Showing when the stock figure was last updated also helps customers judge how current the information is.

---

## Social Concerns

Some producers in the case study already take orders by phone or email. Forcing a grower to reopen a full product form just to change the number of boxes left creates unnecessary work on every update. Research has shown that usability has a real impact on whether UK farmers adopt digital tools (Rose et al., 2016). A more recent survey found that only 17% of responding farmers and growers had reliable mobile reception in all outdoor locations on their farms (National Farmers’ Union, 2026). A short, focused form for stock and seasonal dates is therefore much easier to complete from a phone, especially on a slow or patchy connection.

The correction form already shows a text summary of problems (for example, an end date that is earlier than the start date). That message should name the specific field and explain the rule clearly — for instance, that the end date can be the same as or later than the start date. Keeping the rest of the listing already filled in means the producer can fix the one problem and resubmit without having to re-type the price, quantity, description and other details.

---

## Professional Concerns

The update worker should always check that the signed-in producer actually owns the listing before it saves any change. If one update reduces stock from twelve boxes to eight and a later update reduces it to five, a retry of the first update must leave the stock at five (not put it back to eight). A simple audit record of which account made the change, when it happened, and the quantity before and after gives the operator enough information to investigate if something looks wrong.

When a team member changes a field name in a Camunda form, another developer should confirm that the BPMN model and the corresponding Python worker still use the same variable name. For example, if the end-date field is renamed and the worker is still looking for the old name, a perfectly valid listing could be sent back for correction. Keeping related changes together in version control, and recording the results of one valid date range and one invalid date range, gives the reviewer a clear way to check both paths.

---

## References

- Department for Environment, Food & Rural Affairs (2025) *Organic food: labelling and advertising rules*. Available at: https://www.gov.uk/guidance/organic-food-labelling-rules (Accessed: 29 November 2026).
- Food Standards Agency (2026) *Food allergen labelling and information requirements technical guidance*. Available at: https://www.gov.uk/government/publications/food-allergen-labelling-and-information-requirements-technical-guidance/food-allergen-labelling-and-information-requirements-technical-guidance (Accessed: 3 December 2026).
- Information Commissioner’s Office (2026) *A guide to the data protection principles*. Available at: https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/data-protection-principles/a-guide-to-the-data-protection-principles/ (Accessed: 3 December 2026).
- National Farmers’ Union (2026) *Connectivity issues are holding rural businesses back as farmers call for action*. Available at: https://www.nfuonline.com/news/rural-connectivity-issues-are-holding-farming-businesses-back/ (Accessed: 3 December 2026).
- Rose, D.C. et al. (2016) “Decision support tools for agriculture: Towards effective design and delivery,” *Agricultural Systems*, 149, pp. 165–174. Available at: https://doi.org/10.1016/j.agsy.2016.09.009 (Accessed: 3 December 2026).
