# Limitations

This skill depends on live network access to the kRPC Python docs site.

Known limitations:

- searches are slower than a local index because they crawl the docs live
- results depend on the current HTML structure of the kRPC docs
- request failures can cause partial search coverage
- if the docs site is unavailable, the skill cannot retrieve new evidence

When retrieval is incomplete or fails:

- say what command or lookup was attempted
- say whether the failure was a network issue, an empty match, or an unexpected parsing gap
- avoid claiming that an API exists unless the live docs confirmed it
