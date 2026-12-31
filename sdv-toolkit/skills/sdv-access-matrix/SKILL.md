---
name: sdv-access-matrix
description: Check SportsDataverse page flags, user roles and plan restrictions when a web PR changes audience rules, pricing, admin previews, entitlements or the sign-in gate.
---

# Check access by visitor

Work at the exact reviewed revision in sportsdataverse-web/frontend. Read the current flags, flagGate, pricingNav, planCatalog and planFit modules and the changed page or handler. Record the intended page, navigation link, server action and data operation separately.

1. Run `node --test --experimental-strip-types test/flags.test.ts test/pricingGate.test.ts test/platformPageGuard.test.ts test/visibilityPreview.test.ts test/accessPreview.test.ts`. Report missing fixtures as gaps. Run `npm run test:review -- -g signed-out` against an isolated local app or approved preview using SDV_REVIEW_URL.
2. Compare the current list of visitors and services with the test cases. Include signed out, signed in without API enrollment, Free, Academic, paid plans, member and admin combinations. Check off, on, admin, member, exact plan, mixed audiences and an unavailable catalog. Distinguish the member pricing overview from the comparison and product pages.
3. Check page visibility against the actual route and the corresponding request guard. Verify the server response for HTML and React Flight before trusting a hidden UI. Check actions independently using the repository's authorized test fixtures. Never create a production session, change an account, grant access or flip a production flag for a review.
4. Separate plan exclusions from deployment holds. Confirm historical GraphQL on staged Scale, no live streams there, and the separate live eligibility and readiness checks on Live and Enterprise. If the owning contract changed, cite its revision and test the new contract.

Return the tested revision, environment, viewer, surface, expected result, observed result and reason for each mismatch. Label synthetic profiles, production sign-out and authenticated checks separately. A missing authenticated test remains unverified.
