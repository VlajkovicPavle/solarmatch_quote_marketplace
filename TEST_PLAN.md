# SolarMatch test plan

## What I would automate next

I would test the full account and marketplace flows in a browser. An API test alone cannot show whether each person sees the correct data and controls.

1. **Accounts:** Register as a homeowner and as an installer. Sign in with each account and check its role and available actions. Refresh the page and verify that the session still works. Sign out and verify that a protected page requires login again.
2. **Projects:** Create and edit a project as the homeowner. As an installer, find it with the correct state filter. Verify that the street address stays hidden. On a separate project, confirm that the homeowner can cancel a deletion or complete it.
3. **Quotes:** Submit two offers as one installer. Edit one and withdraw the other. Verify that the withdrawn offer stays in **My quotes** but disappears from the homeowner’s comparison. Submit a competing offer as a second installer.
4. **Acceptance:** Compare the offers by total price, price per watt, and warranty. Accept one offer. Verify that the project closes, exactly one offer wins, and all other pending offers show as declined. Only the installer with the accepted offer can see the street address.

## What I would check by hand before release

- **Full happy path:** Use separate browser sessions for the homeowner and installers. Walk through registration, login, project creation, quote submission, comparison, acceptance, and logout. Check the final status from each account.
- **Two acceptance attempts:** Open different offers in two homeowner tabs. Confirm both as close together as possible. Refresh both tabs and verify that only one offer won.
- **Quote after closure:** Leave a new quote form open in the installer session. Accept an existing quote in the homeowner session. Submit the open form. Verify that the installer sees a clear error and no new quote appears in **My quotes**.
- **Price change before acceptance:** Open the acceptance dialog. Change the price in the installer session before the homeowner confirms. Verify that the old confirmation fails and the homeowner must review the new price.
- **Address privacy:** Copy the closed project URL from the successful installer’s session. Open it as the other installer. Verify that neither the page nor its API response exposes the street address.
